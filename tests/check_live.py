"""
Check a running copy of the project: local, Docker or Hugging Face.

  python -m tests.check_live                                       # after START_DEMO.ps1 or docker compose
  python -m tests.check_live https://NAME-smart-expense-classifier.hf.space

Prints the result and saves it in check_live.log.
"""

import json
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

LOG = Path(__file__).resolve().parent.parent / "check_live.log"
LOCAL_DASHBOARD = "http://localhost:3002"
WAIT_SECONDS = 90  # a new container needs time to load the models

SENTENCES = [  # as the browser writes them after voice input
    ("دفعت فاتورة الكهرباء", "Utilities & Services"),
    ("ركبت ميكروباص للجامعة", "Transportation"),
    ("دفعت مية جنيه في ستاربكس", "Food & Dining"),
    ("Paid for electricity bill", "Utilities & Services"),
    ("Uber ride to the airport", "Transportation"),
]
UNSURE = "دفعت 200 للراجل اللي صلح المواسير"  # our model is not sure, so the LLM should answer


def request(url, body=None):
    data = json.dumps(body).encode() if body else None
    call = urllib.request.Request(url, data, {"Content-Type": "application/json"})
    with urllib.request.urlopen(call, timeout=30) as reply:
        return reply.read()


def wait_for_health(base):
    end = time.time() + WAIT_SECONDS
    while True:
        try:
            return json.loads(request(f"{base}/api/v1/health"))
        except (OSError, ValueError) as error:
            if time.time() > end:
                raise SystemExit(f"No answer from {base}: {error}")
            time.sleep(3)


def check_dashboard(base, report):
    try:
        page = request(f"{base}/dashboard/").decode()
    except urllib.error.HTTPError:
        # START_DEMO.ps1 runs the dashboard on its own port and passes /api on to the API
        through = json.loads(request(f"{LOCAL_DASHBOARD}/api/v1/health"))
        page = request(LOCAL_DASHBOARD).decode()
        report('id="root"' in page and through["status"] == "healthy", f"Dashboard at {LOCAL_DASHBOARD}, connected to the API")
        return
    files = re.findall(r'(?:src|href)="\./([^"]+)"', page)
    sizes = [len(request(f"{base}/dashboard/{name}")) for name in files]
    report(len(files) >= 2 and all(sizes), f"Dashboard and its {len(files)} files")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    base = (sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8000").rstrip("/")
    lines, failed = [], 0

    def report(ok, text):
        nonlocal failed
        failed += not ok
        lines.append(f"{'OK    ' if ok else 'FAILED'} {text}")
        print(lines[-1])

    def classify(text, use_llm):
        return json.loads(request(f"{base}/api/v1/predict", {"text": text, "use_llm": use_llm}))["data"]

    try:
        health = wait_for_health(base)
        report(health["status"] == "healthy", f"API at {base}, version {health['version']}")

        check_dashboard(base, report)

        for text, expected in SENTENCES:
            got = classify(text, False)
            report(got["category"] == expected, f"{text} -> {got['category']} ({got['confidence']:.0%})")

        got = classify("fruits and vegatiables", False)
        report(got["corrected_text"] == "fruits and vegetables", f"Spelling: vegatiables -> {got['corrected_text']}")

        sentence = "اشتريت خضار ودفعت فاتورة الكهرباء"
        found = json.loads(request(f"{base}/api/v1/predict/multi", {"text": sentence}))["expenses"]
        report([e["category"] for e in found] == ["Food & Dining", "Utilities & Services"],
               f"Two expenses: {sentence} -> {' + '.join(e['category'] for e in found)}")

        for vague in ("paid 200", "اشتريت حاجة"):
            got = classify(vague, False)
            report(got["category"] is None and bool(got["message"]), f"Not clear: {vague} -> asks for more details")

        if health["llm_available"]:
            got = classify("اشتريت تفااح من السوق", True)
            report("تفاح" in got["corrected_text"].split(), f"Qwen spelling: تفااح -> {got['corrected_text']}")

        if health["llm_available"]:
            body = {"text": "بعد 200 جنيه للراجل اللي صالح العربي", "use_llm": True, "voice": True}
            got = json.loads(request(f"{base}/api/v1/predict", body))["data"]
            report("دفعت" in got["corrected_text"], f"Misheard by the microphone: {body['text']} -> {got['corrected_text']}")

        got = classify(UNSURE, True)
        if health["llm_available"]:
            report(got["llm_status"] in ("confirmed", "corrected"),
                   f"LLM fallback: {UNSURE} -> {got['category']} ({got['llm_status']})")
        else:
            lines.append("NOTE   LLM fallback is off: GROQ_API_KEY is not set here")
            print(lines[-1])
    except (SystemExit, OSError, ValueError, KeyError) as error:
        report(False, str(error))

    lines.append(f"\n{'Everything works' if not failed else f'{failed} problem(s)'}")
    print(lines[-1])
    LOG.write_text("\n".join(lines) + "\n", encoding="utf-8")
    sys.exit(bool(failed))


if __name__ == "__main__":
    main()
