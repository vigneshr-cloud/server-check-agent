"""Server check agent.

Every 10 minutes the AI picks which checks to run on this server,
reads the results, and writes a short report in simple English.
It can only run the read-only checks listed below. It cannot change anything.
"""
import os
import subprocess
import time

# The only commands the AI is allowed to run
CHECKS = {
    "disk": ["df", "-h", "/"],
    "memory": ["free", "-h"],
    "load": ["uptime"],
    "failed_services": ["systemctl", "--failed", "--no-pager"],
}
MODEL = os.environ.get("MODEL", "claude-haiku-5-5")
EVERY = int(os.environ.get("CHECK_EVERY_SECONDS", "600"))
TOOL = {
    "name": "run_check",
    "description": "Run one read-only check on this Linux server.",
    "input_schema": {
        "type": "object",
        "properties": {"check": {"type": "string", "enum": list(CHECKS)}},
        "required": ["check"],
    },
}
TASK = (
    "Check this server. Use the tool for each check you need. "
    "Then write a report in 3 short lines of simple English: "
    "is it healthy, what is the biggest risk, and what to do next. No markdown."
)


def run_check(check):
    if check not in CHECKS:
        return "This check is not allowed."
    r = subprocess.run(CHECKS[check], capture_output=True, text=True, timeout=20)
    return (r.stdout or r.stderr)[:2000]


def ask_ai(client):
    messages = [{"role": "user", "content": TASK}]
    for _ in range(6):  # never loop forever
        reply = client.messages.create(model=MODEL, max_tokens=1000, tools=[TOOL], messages=messages)
        if reply.stop_reason != "tool_use":
            return "".join(b.text for b in reply.content if b.type == "text")
        results = []
        for b in reply.content:
            if b.type == "tool_use":
                check = b.input.get("check", "")
                print(f"  AI chose: {check}")
                results.append({"type": "tool_result", "tool_use_id": b.id, "content": run_check(check)})
        messages += [{"role": "assistant", "content": reply.content}, {"role": "user", "content": results}]
    return "Stopped: too many steps."


def main():
    key = os.environ.get("API_KEY", "").strip()
    client = None
    if key and key != "your-key":
        from anthropic import Anthropic
        client = Anthropic(api_key=key)
    print("Agent started.", "Mode: AI" if client else "Mode: demo (no API key, no cost)")
    while True:
        print("Checking the server...")
        try:
            print(ask_ai(client) if client else "\n".join(run_check(c) for c in CHECKS))
        except Exception as e:
            print("ERROR:", type(e).__name__, str(e)[:200])
        print(f"Next check in {EVERY} seconds.")
        time.sleep(EVERY)


if __name__ == "__main__":
    main()
