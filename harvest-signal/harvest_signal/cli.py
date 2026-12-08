"""Command-line interface (also reachable via ``python harvest.py``)."""

from __future__ import annotations

import argparse
import sys
import traceback

from .config import DEFAULT_MODEL, load_settings
from .errors import HarvestError
from .io_utils import redact
from .pipeline import (
    export_saved_report,
    reparse_saved_response,
    run_analysis,
    summarize,
    validate_saved_output,
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="harvest-signal",
        description="Sankranti/Pongal 2027 evidence-based sentiment analysis.",
    )
    parser.add_argument("--debug", action="store_true", help="Show tracebacks on failure.")
    sub = parser.add_subparsers(dest="command")

    run = sub.add_parser("run", help="Analyse saved evidence with Gemini (default).")
    run.add_argument("--model", default=DEFAULT_MODEL, help="Gemini model name.")
    run.add_argument("--attempts", type=int, default=3, choices=range(1, 6), metavar="1-5")
    run.add_argument("--date", dest="analysis_date", help="Analysis date, YYYY-MM-DD.")

    sub.add_parser("reparse", help="Re-parse data/gemini_raw.txt without calling the API.")
    sub.add_parser("validate", help="Validate data/harvest_report.json offline.")
    sub.add_parser("export", help="Rebuild the Markdown summary and CSV from the report.")
    return parser


def _dispatch(args: argparse.Namespace):
    command = args.command or "run"
    if command == "run":
        overrides = {
            "model_name": getattr(args, "model", DEFAULT_MODEL),
            "attempts": getattr(args, "attempts", 3),
        }
        if getattr(args, "analysis_date", None):
            overrides["analysis_date"] = args.analysis_date
        return run_analysis(load_settings(**overrides))
    settings = load_settings()
    if command == "reparse":
        return reparse_saved_response(settings)
    if command == "export":
        data = export_saved_report(settings)
        print(f"Wrote {settings.summary_path.name} and {settings.matrix_path.name}")
        return data
    data = validate_saved_output(settings)
    print("harvest_report.json is valid.")
    return data


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        data = _dispatch(args)
    except KeyboardInterrupt:
        print("\nStopped by user.", file=sys.stderr)
        return 130
    except HarvestError as exc:
        print(f"\nFAILED: {exc}", file=sys.stderr)
        return 1
    except Exception as exc:  # noqa: BLE001 - last-resort boundary
        settings = load_settings()
        print(
            f"\nUNEXPECTED ERROR ({type(exc).__name__}): "
            f"{redact(str(exc), settings.secret_value())}",
            file=sys.stderr,
        )
        if args.debug:
            print(redact(traceback.format_exc(), settings.secret_value()), file=sys.stderr)
        else:
            print("Re-run with --debug for details.", file=sys.stderr)
        return 2

    for label, value in summarize(data).items():
        print(f"{label}: {value}")
    return 0
