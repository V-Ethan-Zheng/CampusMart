"""Unittest entry point for all Gherkin BDD acceptance scenarios."""

from __future__ import annotations

from pathlib import Path
import re
import unittest

from tests.acceptance.gherkin_runner import (
    Scenario,
    load_all_scenarios,
    load_step_modules,
    run_scenario,
)


def _slugify(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_")


def _make_scenario_test(scenario: Scenario):
    def test_method(self: unittest.TestCase) -> None:
        run_scenario(scenario)

    test_method.__doc__ = f"{' '.join(scenario.tags)} {scenario.feature_name}: {scenario.name}"
    return test_method


class TestCampusMartAcceptance(unittest.TestCase):
    """Dynamically populated with one test method per Gherkin Scenario in features/*.feature."""


def _register_acceptance_scenarios() -> None:
    load_step_modules()
    features_dir = Path(__file__).resolve().parents[1] / "features"
    for index, scenario in enumerate(load_all_scenarios(features_dir), start=1):
        tag_prefix = _slugify("_".join(scenario.tags)) or f"scenario_{index}"
        method_name = f"test_{index:02d}_{tag_prefix}_{_slugify(scenario.name)}"
        setattr(TestCampusMartAcceptance, method_name, _make_scenario_test(scenario))


_register_acceptance_scenarios()


if __name__ == "__main__":
    unittest.main()
