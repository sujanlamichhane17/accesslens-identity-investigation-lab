"""Command-line entry point for an offline investigation."""
import argparse
import json
from pathlib import Path

from .engine import investigate, load_events, summarize
from .report import render_report
from .policy import compare_policies


def main():
    p = argparse.ArgumentParser(description="Replay synthetic identity events and create a local triage report.")
    p.add_argument("--input", type=Path, default=Path("data/events.ndjson"))
    p.add_argument("--out", type=Path, default=Path("output"))
    args = p.parse_args()
    try:
        events = load_events(args.input)
        cases = investigate(events)
    except (ValueError, OSError) as exc:
        p.error(str(exc))
    report = {"dataset": "Synthetic lab data", "summary": summarize(events, cases), "cases": cases, "policy": compare_policies(events)}
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "cases.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    (args.out / "index.html").write_text(render_report(report), encoding="utf-8")
    print(f"{len(events)} events -> {len(cases)} cases; {report['summary']['high']} high priority")
    print(f"Report: {args.out / 'index.html'}")


if __name__ == "__main__":
    main()
