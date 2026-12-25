"""Allow running the BDD acceptance suite via ``python -m tests.acceptance``."""

from pathlib import Path

from .gherkin_runner import run_cli

if __name__ == "__main__":
    raise SystemExit(run_cli(report_dir=Path(__file__).resolve().parents[2] / "reports"))
