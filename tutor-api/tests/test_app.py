"""Offline tests for the tutor API, with a fake Managed Agents client."""
import json
import os
import pathlib
import sys
import time
from contextlib import contextmanager
from types import SimpleNamespace as NS

os.environ.setdefault("ANTHROPIC_API_KEY", "test-key")
os.environ["AGENT_IDS"] = json.dumps({"option-theory": "agent_test"})
os.environ["ENVIRONMENT_ID"] = "env_test"
os.environ["LOCK_FILE"] = "/nonexistent"
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

import app  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402


def ev(type_, id_, **kw):
    return NS(type=type_, id=id_, processed_at="2026-01-01T00:00:00Z", **kw)


class FakeEvents:
    def __init__(self, before, after):
        self.before, self.after = before, after
        self.sent, self.sent_message = [], False

    def list(self, session_id, **kw):
        return list(self.before) + (list(self.after) if self.sent_message else [])

    def send(self, session_id, events):
        self.sent.extend(events)
        if any(e["type"] == "user.message" for e in events):
            self.sent_message = True

    @contextmanager
    def stream(self, session_id, **kw):
        assert kw.get("event_deltas") == ["agent.message"]
        yield iter([
            NS(type="event_delta", event_id="sevt_new", delta=NS(index=0, content=NS(type="text", text="Hel"))),
        ])


class FakeSessions:
    def __init__(self, events):
        self.events = events
        self.created = []

    def create(self, **kw):
        self.created.append(kw)
        return NS(id="sesn_abcdefghij")

    def retrieve(self, session_id):
        return NS(id=session_id, status="idle", metadata={"module": "option-theory"})


def fake_client(before, after):
    events = FakeEvents(before, after)
    return NS(beta=NS(sessions=FakeSessions(events))), events


OLD = [ev("user.message", "sevt_old1"), ev("agent.message", "sevt_old2", content=[NS(type="text", text="old")]),
       ev("session.status_idle", "sevt_old3", stop_reason=NS(type="end_turn"), stop_details=None)]


def test_run_turn_yields_only_new_events_and_denies_asks():
    after = [
        ev("user.message", "sevt_u"),
        ev("agent.tool_use", "sevt_t1", name="bash", evaluated_permission="ask"),
        ev("agent.tool_use", "sevt_t2", name="web_fetch", evaluated_permission="allow"),
        ev("session.status_idle", "sevt_i1", stop_reason=NS(type="requires_action"), stop_details=None),
        ev("agent.message", "sevt_new", content=[NS(type="text", text="Hello learner")]),
        ev("session.status_idle", "sevt_i2", stop_reason=NS(type="end_turn"), stop_details=None),
    ]
    fake, events = fake_client(OLD, after)
    out = list(app.run_turn("sesn_abcdefghij", "hi", time.monotonic() + 30, api=fake))
    types = [o["type"] for o in out]
    assert "old" not in json.dumps(out)
    assert out[-1] == {"type": "done", "reason": "end_turn"}
    assert {"type": "message", "id": "sevt_new", "text": "Hello learner"} in out
    assert {"type": "status", "text": "Running a calculation"} in out
    assert types.count("done") == 1
    denies = [e for e in events.sent if e["type"] == "user.tool_confirmation"]
    assert denies == [{"type": "user.tool_confirmation", "tool_use_id": "sevt_t1", "result": "deny",
                       "deny_message": denies[0]["deny_message"]}]


def test_budget_and_refusal_reasons():
    after = [ev("session.status_idle", "sevt_b", stop_reason=NS(type="budget_reached"), stop_details=None)]
    fake, _ = fake_client([], after)
    assert list(app.run_turn("sesn_abcdefghij", "hi", time.monotonic() + 30, api=fake))[-1]["reason"] == "budget_reached"
    after = [ev("session.status_idle", "sevt_r", stop_reason=NS(type="end_turn"), stop_details=NS(type="refusal"))]
    fake, _ = fake_client([], after)
    assert list(app.run_turn("sesn_abcdefghij", "hi", time.monotonic() + 30, api=fake))[-1]["reason"] == "refusal"


def test_chat_endpoint_streams_sse(monkeypatch):
    after = [ev("agent.message", "sevt_m", content=[NS(type="text", text="Delta is...")]),
             ev("session.status_idle", "sevt_i", stop_reason=NS(type="end_turn"), stop_details=None)]
    fake, _ = fake_client([], after)
    monkeypatch.setattr(app, "client", fake)
    c = TestClient(app.app)
    r = c.post("/api/chat", json={"module": "option-theory", "message": "What is delta?"})
    assert r.status_code == 200
    payloads = [json.loads(line[6:]) for line in r.text.splitlines() if line.startswith("data: ")]
    assert payloads[0] == {"type": "session", "session_id": "sesn_abcdefghij"}
    assert payloads[-1]["type"] == "done"
    created = fake.beta.sessions.created[0]
    assert created["async_tools"] == {"type": "enabled"}
    assert created["budget"]["max_list_cost"]["currency"] == "USD"
    assert created["metadata"]["module"] == "option-theory"


def test_validation():
    c = TestClient(app.app)
    assert c.post("/api/chat", json={"module": "nope", "message": "x"}).status_code == 404
    assert c.post("/api/chat", json={"module": "technical-analysis", "message": "x"}).status_code == 503
    assert c.post("/api/chat", json={"module": "option-theory", "message": "x" * 5000}).status_code == 400
    assert c.get("/api/health").json()["agents"] == ["option-theory"]


def test_lock_file_lookup(tmp_path, monkeypatch):
    lock = tmp_path / "claude-lock.json"
    lock.write_text(json.dumps({"resources": {
        "./agents/varsity-insurance.md": {"id": "agent_ins"},
        "./environments/varsity-tutor.yaml": {"id": "env_x"},
    }}))
    monkeypatch.setenv("LOCK_FILE", str(lock))
    monkeypatch.delenv("AGENT_IDS")
    monkeypatch.delenv("ENVIRONMENT_ID")
    agents, env = app.load_ids()
    assert agents == {"insurance": "agent_ins"} and env == "env_x"


def test_stream_is_read_lazily():
    """The live stream never ends on its own; run_turn must not read past the turn's end."""
    def endless():
        yield ev("agent.message", "sevt_a", content=[NS(type="text", text="hi")])
        yield ev("session.status_idle", "sevt_b", stop_reason=NS(type="end_turn"), stop_details=None)
        raise AssertionError("read past the end of the turn")

    fake, events = fake_client([], [])
    events.stream = contextmanager(lambda session_id, **kw: (yield endless()))
    out = list(app.run_turn("sesn_abcdefghij", "hi", time.monotonic() + 30, api=fake))
    assert [o["type"] for o in out] == ["message", "done"]
