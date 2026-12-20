"""Varsity tutor API: a thin proxy between the static site and Claude Managed Agents.

The browser never sees the Anthropic credential. For each chat turn it calls
POST /api/chat; this service creates (or reuses) a Managed Agents session for the
module's tutor agent, sends the learner's message, and streams the agent's reply
back as server-sent events.

Agent and environment IDs come from claude-lock.json (written by `ant apply`),
or from the AGENT_IDS / ENVIRONMENT_ID environment variables.
"""
from __future__ import annotations

import itertools
import json
import logging
import os
import pathlib
import re
import threading
import time
from collections import defaultdict, deque
from typing import Iterator

import anthropic
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

log = logging.getLogger("tutor-api")
logging.basicConfig(level=os.environ.get("LOG_LEVEL", "INFO"))

ROOT = pathlib.Path(__file__).resolve().parent
MODULE_SLUGS = {
    "introduction-to-stock-markets", "technical-analysis", "fundamental-analysis",
    "futures-trading", "option-theory", "option-strategies", "markets-and-taxation",
    "commodities-currency-government-securities", "risk-management", "trading-systems",
    "personalfinance", "innerworth", "financial-modelling", "insurance", "sector-analysis",
    "social-stock-exchanges-sses", "national-pension-scheme",
}
SESSION_ID_RE = re.compile(r"^sesn_[A-Za-z0-9]{8,64}$")


def _env_int(name: str, default: int) -> int:
    try:
        return int(os.environ.get(name, default))
    except ValueError:
        return default


SESSION_BUDGET_CENTS = _env_int("SESSION_BUDGET_CENTS", 50)  # hard cap per chat session, USD cents
TURN_TIMEOUT_S = _env_int("TURN_TIMEOUT_SECONDS", 180)
MAX_MESSAGE_CHARS = _env_int("MAX_MESSAGE_CHARS", 2000)
RATE_LIMIT_PER_HOUR = _env_int("RATE_LIMIT_PER_HOUR", 30)  # messages per client IP
MAX_CONCURRENT_TURNS = _env_int("MAX_CONCURRENT_TURNS", 16)
TRUST_PROXY = os.environ.get("TRUST_PROXY", "0") == "1"
ALLOWED_ORIGINS = [
    o.strip()
    for o in os.environ.get(
        "ALLOWED_ORIGINS", "https://akashtalole.github.io,http://127.0.0.1:8000,http://localhost:8000"
    ).split(",")
    if o.strip()
]


# --------------------------------------------------------------------------- config

def load_ids() -> tuple[dict[str, str], str | None]:
    """Return ({module slug: agent id}, environment id)."""
    agents: dict[str, str] = {}
    env_id = os.environ.get("ENVIRONMENT_ID") or None
    lock_path = pathlib.Path(os.environ.get("LOCK_FILE", ROOT.parent / "claude-lock.json"))
    if lock_path.exists():
        resources = json.loads(lock_path.read_text()).get("resources", {})
        for key, value in resources.items():
            rid = value.get("id") if isinstance(value, dict) else None
            if not rid:
                continue
            match = re.search(r"agents/varsity-([a-z0-9-]+)\.md$", key)
            if match and match.group(1) in MODULE_SLUGS:
                agents[match.group(1)] = rid
            elif key.endswith("environments/varsity-tutor.yaml") and not env_id:
                env_id = rid
    if os.environ.get("AGENT_IDS"):
        agents.update(json.loads(os.environ["AGENT_IDS"]))
    return agents, env_id


AGENT_IDS, ENVIRONMENT_ID = load_ids()
client = anthropic.Anthropic()  # ANTHROPIC_API_KEY (or another credential the SDK resolves)


# --------------------------------------------------------------------------- limits

class RateLimiter:
    def __init__(self, per_hour: int):
        self.per_hour = per_hour
        self.hits: dict[str, deque[float]] = defaultdict(deque)
        self.lock = threading.Lock()

    def allow(self, key: str) -> bool:
        now = time.monotonic()
        with self.lock:
            q = self.hits[key]
            while q and now - q[0] > 3600:
                q.popleft()
            if len(q) >= self.per_hour:
                return False
            q.append(now)
            return True


limiter = RateLimiter(RATE_LIMIT_PER_HOUR)
turn_slots = threading.BoundedSemaphore(MAX_CONCURRENT_TURNS)


# --------------------------------------------------------------------------- sessions

def create_session(slug: str) -> str:
    params = dict(
        agent=AGENT_IDS[slug],
        environment_id=ENVIRONMENT_ID,
        title=f"Varsity tutor: {slug}",
        metadata={"module": slug, "source": "varsity-study-companion"},
        budget={"type": "limit", "max_list_cost": {"amount": str(SESSION_BUDGET_CENTS), "currency": "USD"}},
    )
    try:
        session = client.beta.sessions.create(async_tools={"type": "enabled"}, **params)
    except anthropic.BadRequestError as error:
        if "async_tools_unsupported" not in str(error):
            raise
        log.warning("async tools unsupported for %s; creating session without them", slug)
        session = client.beta.sessions.create(**params)
    log.info("created session %s for %s", session.id, slug)
    return session.id


def reusable_session(session_id: str | None, slug: str) -> str | None:
    """Return session_id if it is a live tutor session for this module, else None."""
    if not session_id or not SESSION_ID_RE.match(session_id):
        return None
    try:
        session = client.beta.sessions.retrieve(session_id)
    except anthropic.NotFoundError:
        return None
    metadata = getattr(session, "metadata", None) or {}
    if metadata.get("module") != slug or session.status == "terminated":
        return None
    return session.id


def _text_of(event) -> str:
    return "".join(b.text for b in (getattr(event, "content", None) or []) if getattr(b, "type", "") == "text")


TOOL_LABELS = {"bash": "Running a calculation", "web_fetch": "Reading a Varsity chapter"}


def run_turn(session_id: str, text: str, deadline: float, api=None) -> Iterator[dict]:
    """Send one learner message and yield UI events until the agent's turn ends.

    Yields dicts: {type: delta|message|status|error|done, ...}.
    """
    api = api or client
    events = api.beta.sessions.events
    # Everything already in the session belongs to earlier turns.
    seen: set[str] = {e.id for e in events.list(session_id)}
    events.send(session_id, events=[{"type": "user.message", "content": [{"type": "text", "text": text}]}])

    def handle(event) -> dict | None:
        etype = getattr(event, "type", "")
        if etype == "event_delta":
            if event.event_id in seen:
                return None
            content = getattr(event.delta, "content", None)
            if getattr(content, "type", "") == "text":
                return {"type": "delta", "id": event.event_id, "index": event.delta.index, "text": content.text}
            return None
        eid = getattr(event, "id", None)
        if not eid or eid in seen:
            return None
        seen.add(eid)
        if etype == "agent.message":
            return {"type": "message", "id": eid, "text": _text_of(event)}
        if etype in ("agent.tool_use", "agent.mcp_tool_use", "agent.custom_tool_use"):
            if getattr(event, "evaluated_permission", None) == "ask":
                # Nobody can review calls for anonymous visitors: decline anything held for approval.
                events.send(session_id, events=[{
                    "type": "user.tool_confirmation", "tool_use_id": eid, "result": "deny",
                    "deny_message": "Tool calls that need approval aren't available in the public tutor.",
                }])
            return {"type": "status", "text": TOOL_LABELS.get(getattr(event, "name", ""), "Working")}
        if etype == "agent.thinking":
            return {"type": "status", "text": "Thinking"}
        if etype == "session.error":
            err = getattr(event, "error", None)
            log.warning("session %s error: %s", session_id, getattr(err, "message", err))
            return {"type": "status", "text": "Retrying"}
        if etype == "session.status_idle":
            reason = getattr(getattr(event, "stop_reason", None), "type", "end_turn")
            if reason == "requires_action":
                return None
            details = getattr(event, "stop_details", None)
            if details is not None and getattr(details, "type", None) == "refusal":
                reason = "refusal"
            return {"type": "done", "reason": reason}
        if etype == "session.status_terminated":
            return {"type": "done", "reason": "terminated"}
        return None

    while True:
        if time.monotonic() > deadline:
            events.send(session_id, events=[{"type": "user.interrupt"}])
            yield {"type": "done", "reason": "timeout"}
            return
        try:
            with events.stream(session_id, event_deltas=["agent.message"]) as stream:
                history = [e for e in events.list(session_id) if getattr(e, "processed_at", None)]
                for event in itertools.chain(history, stream):  # lazy: the stream stays open
                    out = handle(event)
                    if out:
                        yield out
                        if out["type"] == "done":
                            return
                    if time.monotonic() > deadline:
                        break
        except anthropic.APIStatusError as error:
            if error.status_code in (400, 401, 403, 404):
                raise
            log.warning("stream error on %s: %s; reconnecting", session_id, error)
        except anthropic.APIConnectionError as error:
            log.warning("stream dropped on %s: %s; reconnecting", session_id, error)
        time.sleep(1)


# --------------------------------------------------------------------------- HTTP

app = FastAPI(title="Varsity tutor API", docs_url=None, redoc_url=None)
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)


class ChatRequest(BaseModel):
    module: str
    message: str = Field(min_length=1)
    session_id: str | None = None


def client_ip(request: Request) -> str:
    if TRUST_PROXY and request.headers.get("x-forwarded-for"):
        return request.headers["x-forwarded-for"].split(",")[0].strip()
    return request.client.host if request.client else "unknown"


@app.get("/api/health")
def health():
    return {"ok": True, "agents": sorted(AGENT_IDS), "environment": bool(ENVIRONMENT_ID)}


def sse(data: dict) -> str:
    return f"data: {json.dumps(data, ensure_ascii=False)}\n\n"


@app.post("/api/chat")
def chat(body: ChatRequest, request: Request):
    slug = body.module
    if slug not in MODULE_SLUGS:
        raise HTTPException(404, "Unknown module")
    if slug not in AGENT_IDS or not ENVIRONMENT_ID:
        raise HTTPException(503, "The tutor for this module isn't configured yet")
    message = body.message.strip()
    if not message or len(message) > MAX_MESSAGE_CHARS:
        raise HTTPException(400, f"Messages must be 1-{MAX_MESSAGE_CHARS} characters")
    if not limiter.allow(client_ip(request)):
        raise HTTPException(429, "You've reached the hourly message limit. Please try again later.")
    if not turn_slots.acquire(blocking=False):
        raise HTTPException(503, "The tutor is busy. Please try again in a minute.")

    def stream() -> Iterator[str]:
        try:
            session_id = reusable_session(body.session_id, slug) or create_session(slug)
            yield sse({"type": "session", "session_id": session_id})
            for item in run_turn(session_id, message, time.monotonic() + TURN_TIMEOUT_S):
                yield sse(item)
        except anthropic.APIError as error:
            log.exception("tutor turn failed: %s", error)
            yield sse({"type": "error", "text": "The tutor couldn't answer right now. Please try again."})
            yield sse({"type": "done", "reason": "error"})
        finally:
            turn_slots.release()

    return StreamingResponse(
        stream(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )
