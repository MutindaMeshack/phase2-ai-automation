"""Run the sample cases through the real AI and save the results to runs/.

    python week7/poultry-triage/run_cases.py            # all cases
    python week7/poultry-triage/run_cases.py --only 1   # one case
    python week7/poultry-triage/run_cases.py --text "your own words here"

Needs ANTHROPIC_API_KEY in week7/poultry-triage/.env. Each case is one real
AI call with searches, so it takes about 10 to 40 seconds and costs a little.
"""
import argparse
import json
import logging
import sys
import time
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
load_dotenv(HERE / ".env")

import triage  # noqa: E402  (after the path and .env are set up)


def show(case, result, seconds):
    print(f"\n=== Case {case['id']} ({seconds:.1f}s) ===")
    print(case["text"])
    print(f"Call a vet today: {result['call_vet_today']}   (keyword rules alone expected {case['expect_red_flag']})")
    if result["red_flags"]:
        for reason in result["red_flags"]:
            print(f"  red flag: {reason}")
    analysis = result["analysis"]
    if analysis is None:
        print(f"AI: no answer ({result['ai_error']})")
        return
    print(f"Likely: {analysis['likely_disease']} | confidence: {analysis['confidence']}")
    print(f"Summary: {analysis['summary']}")
    print(f"Treatment: {analysis['treatment_type']}")
    for med in analysis["medicines"]:
        print(f"  medicine: {med['name']}  <- {med['source_url']}")
    print(f"Precautions: {len(analysis['precautions'])}, questions for vet: {len(analysis['questions_for_vet'])}")
    hosts = sorted({s["url"].split("/")[2] for s in result["sources"]})
    print(f"Sites found ({len(result['sources'])} pages): {', '.join(hosts)}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--only", type=int, help="run just this case id")
    parser.add_argument("--text", help="run your own symptom text (also good for testing empty input)")
    args = parser.parse_args()

    logging.basicConfig(level=logging.INFO, format="%(levelname)s:%(name)s:%(message)s")
    cases = json.loads((HERE / "sample_cases.json").read_text(encoding="utf-8"))
    if args.only:
        cases = [c for c in cases if c["id"] == args.only]
    if args.text is not None:
        cases = [{"id": 0, "expect_red_flag": "not set", "text": args.text}]

    print(f"Search mode: {triage.search_mode()}")
    client = triage.make_client()
    out_dir = HERE / "runs"
    out_dir.mkdir(exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")

    for case in cases:
        started = time.time()
        try:
            result = triage.triage(client, case["text"])
        except Exception as err:  # keep going so one failure does not hide the rest
            print(f"\n=== Case {case['id']} FAILED: {type(err).__name__}: {err}")
            continue
        seconds = time.time() - started
        show(case, result, seconds)
        (out_dir / f"{stamp}-case{case['id']}.json").write_text(
            json.dumps({"case": case, "seconds": round(seconds, 1), "result": result}, indent=2),
            encoding="utf-8",
        )


if __name__ == "__main__":
    main()