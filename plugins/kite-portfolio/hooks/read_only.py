#!/usr/bin/env python3
"""Allow only Kite calls known to be read-only.

It's a list of what's allowed, not of what's banned, so a new trading feature on
Zerodha's side is blocked until someone has looked at it. This matters most for
GTTs and alerts: unlike ordinary orders, Kite MCP doesn't ask for approval on them.
"""
import json
import sys

ANY = None  # every mode of the tool only reads
ALLOWED = {
    "portfolio": {"profile", "margins", "holdings", "positions"},
    "market": {"quote", "ltp", "ohlc", "historical", "search", "option_chain"},
    "mutual_funds": {"holdings"},
    "orders": {"list", "history", "trades", "all_trades", "approval_status", "permissions"},
    "gtt": {"list"},
    "alerts": {"get"},
    "session": {"status", "logout"},
    "help": ANY,
    "open_kite_view": ANY,
}


def refusal(tool_name, tool_input):
    """Why this call is blocked, or None if it's allowed."""
    tool = tool_name.rsplit("__", 1)[-1]
    if tool not in ALLOWED:
        return f"kite-portfolio is read-only and doesn't recognise the Kite tool '{tool}', so it was blocked."
    modes = ALLOWED[tool]
    mode = tool_input.get("mode") if isinstance(tool_input, dict) else None
    if modes is ANY or (isinstance(mode, str) and mode in modes):
        return None
    return (f"kite-portfolio is read-only, so {tool} '{mode}' was blocked. Don't try another way to do it. "
            "Tell the user they can place or change orders, GTTs and alerts themselves in Kite.")


if __name__ == "__main__":
    call = json.load(sys.stdin)
    reason = refusal(call["tool_name"], call.get("tool_input"))
    if reason:
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": reason}}))
