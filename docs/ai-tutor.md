---
title: AI tutor
---

# AI tutor

Every module page has an **AI tutor**: a Claude agent set up for that module, with the module's study notes and chapter list built in. It can also read the Varsity chapters themselves, and it can run small Python calculations.

## What you can ask

<div class="grid cards" markdown>

-   :material-chat-question: **Ask anything**

    ---

    "Why does theta speed up near expiry?" · "What's the difference between ROE and ROCE?"

-   :material-lightbulb-on: **Explain simply**

    ---

    A first-principles overview of the module, with an everyday analogy.

-   :material-format-list-checks: **Quiz me**

    ---

    Five multiple-choice questions, with the answers and explanations at the end.

-   :material-cards: **Flashcards**

    ---

    Ten flashcards on the module's key terms and ideas.

-   :material-calculator-variant: **Worked example**

    ---

    A realistic example with ₹ amounts. The tutor uses Python for the maths, such as option payoffs, CAGR, margins or position sizes.

-   :material-link-variant: **Points you to the source**

    ---

    Answers link to the Varsity chapter that covers the topic, so you can read the full lesson there.

</div>

!!! warning "Use it as a study aid"
    AI answers can be wrong. The tutor explains concepts. It doesn't give investment advice or stock tips, and tax and regulatory details can be out of date. What you type is sent to Anthropic's Claude to generate the reply. Don't share personal or financial details.

---

## How it works (for maintainers)

```text
Browser (this site) ──POST /api/chat──▶ tutor-api (FastAPI, holds the API key)
                                          │  one Managed Agents session per chat
                                          ▼
                       Claude Managed Agents: 17 tutor agents, one per module
                       (agents/varsity-<module>.md) in a sandbox that can
                       reach zerodha.com only
```

- **Agents:** `scripts/build_agents.py` writes one agent per module to `agents/`. Each file's frontmatter is the agent's configuration and its body is the system prompt (module notes, chapter list, teaching rules). The tools are `bash` for calculations and `web_fetch` limited to `zerodha.com`, under the `auto` permission policy. Web search is off.
- **Environment:** `environments/varsity-tutor.yaml` is a cloud sandbox with networking limited to `zerodha.com`, and no package managers or secrets.
- **Backend:** `tutor-api/` creates a session per chat with async tools on and a hard spend cap (`SESSION_BUDGET_CENTS`, default 50¢). It streams the reply to the browser, and declines any tool call that would need human approval. It also limits messages per IP per hour and the number of turns running at once.

### Set it up

1. **Sign in to the Anthropic CLI.**

    ```bash
    ant auth login   # or set ANTHROPIC_API_KEY
    ```

2. **Create the agents and the environment** from the repository root. Review the plan first, then apply. This writes `claude-lock.json`, which you then commit.

    ```bash
    python scripts/build_agents.py
    ant apply --dry-run agents environments
    ant apply agents environments
    ```

3. **Deploy `tutor-api/`** to any container host (Cloud Run, Fly.io, Render and so on). Build from the repository root so `claude-lock.json` is included, and set `ANTHROPIC_API_KEY`, plus `ALLOWED_ORIGINS` for the site's origin.

    ```bash
    docker build -f tutor-api/Dockerfile -t varsity-tutor-api .
    ```

4. **Point the site at the API.** Add a repository variable `TUTOR_API_URL` (Settings → Secrets and variables → Actions → Variables) with the API's base URL, then re-run the Pages workflow.

To change a tutor's behaviour, edit `scripts/build_agents.py` or the module's notes. Then run it again and `ant apply`: each agent gets a new version, and new chats use it.

| Setting (env var) | Default | Purpose |
|---|---|---|
| `ANTHROPIC_API_KEY` | (required) | Credential for the Managed Agents API |
| `ALLOWED_ORIGINS` | GitHub Pages and localhost | CORS origins allowed to call the API |
| `SESSION_BUDGET_CENTS` | `50` | Hard spend cap per chat session, in US cents |
| `RATE_LIMIT_PER_HOUR` | `30` | Messages per client IP per hour |
| `MAX_CONCURRENT_TURNS` | `16` | Turns running at once across all users |
| `TURN_TIMEOUT_SECONDS` | `180` | Longest a single reply may run before it's interrupted |
| `TRUST_PROXY` | `1` in Docker | Read the client IP from `X-Forwarded-For` |
| `LOCK_FILE`, `AGENT_IDS`, `ENVIRONMENT_ID` | `claude-lock.json` | Where agent and environment IDs come from |
