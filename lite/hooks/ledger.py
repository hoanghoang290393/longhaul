#!/usr/bin/env python3
"""A ledger that survives compaction and restarts. Events: PreCompact, PostCompact, SessionStart.

- PreCompact: tells the summariser what must survive (ledger path, open tasks, running processes, numbers).
- PostCompact: appends the compact summary to .longhaul/LEDGER.md with a timestamp.
- SessionStart: feeds the newest part of LEDGER.md back to Claude, so a fresh, resumed or
  compacted session continues from the last unfinished step instead of starting over.
"""
import os
from _common import read_input, state_dir, emit, now

MAX_CTX = 6000  # well under the 10,000-character hook output cap
HEADER = "# Ledger\nOne line per milestone. Claude: append here after every finished step.\n"
KEEP = ("Keep, verbatim: (1) the path .longhaul/LEDGER.md and that it is the source of truth; "
        "(2) every unfinished task with its next concrete step; (3) every background process, server, "
        "temp file or branch this session created and has not cleaned up; (4) numbers measured so far "
        "(test counts, sizes, money, tokens). Drop narration.")


def main():
    data = read_input()
    d = state_dir(data)
    ledger = os.path.join(d, "LEDGER.md")
    ev = data.get("hook_event_name")

    if ev == "PreCompact":
        # PreCompact stdout is plain text that becomes extra instructions for the summary
        print(KEEP)
        return

    if ev == "PostCompact":
        summary = (data.get("compact_summary") or "").strip()
        if summary:
            if not os.path.exists(ledger):
                with open(ledger, "w") as f:
                    f.write(HEADER)
            with open(ledger, "a") as f:
                f.write(f"\n## {now()} compacted ({data.get('trigger', 'auto')})\n{summary}\n")
        emit({})

    if ev == "SessionStart":
        if not os.path.exists(ledger):
            with open(ledger, "w") as f:
                f.write(HEADER)
        with open(ledger) as f:
            text = f.read()
        tail = text[-MAX_CTX:]
        ctx = ("Longhaul: this project keeps its memory in .longhaul/LEDGER.md. Read the latest entries "
               "below, continue from the last unfinished step, and append one line after each finished step.\n---\n"
               + tail)
        emit({"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": ctx}})

    emit({})


if __name__ == "__main__":
    main()
