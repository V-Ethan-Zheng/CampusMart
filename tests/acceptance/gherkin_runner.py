"""Lightweight, zero-dependency Gherkin (.feature) BDD runner for CampusMart.

Supports Cucumber-style expression syntax (``{int}``, custom ``{param}`` types)
as well as regular expressions (``^...$``), and can be executed either via
``unittest`` or directly as a CLI script to emit pretty console output and
JSON/HTML reports.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
import html
import json
import re
from typing import Any, Callable


@dataclass(frozen=True)
class StepLine:
    keyword: str
    effective_keyword: str
    text: str
    line_number: int


@dataclass(frozen=True)
class Scenario:
    feature_name: str
    feature_file: Path
    tags: tuple[str, ...]
    name: str
    line_number: int
    steps: tuple[StepLine, ...]


@dataclass
class ScenarioContext:
    """Fresh per-scenario state bag shared across Given / When / Then steps."""

    data: dict[str, Any] = field(default_factory=dict)

    def __getattr__(self, name: str) -> Any:
        try:
            return self.data[name]
        except KeyError as exc:
            raise AttributeError(name) from exc

    def __setattr__(self, name: str, value: Any) -> None:
        if name == "data":
            super().__setattr__(name, value)
        else:
            self.data[name] = value


@dataclass(frozen=True)
class _ParameterType:
    name: str
    pattern: str
    converter: Callable[[str], Any]


@dataclass(frozen=True)
class _StepDefinition:
    keyword: str
    raw_pattern: str
    regex: re.Pattern[str]
    converters: tuple[Callable[[str], Any], ...]
    func: Callable[..., Any]


class StepRegistry:
    """Stores custom parameter types and Given/When/Then step definitions."""

    def __init__(self) -> None:
        self._param_types: dict[str, _ParameterType] = {
            "int": _ParameterType("int", r"-?[0-9]+", int),
        }
        self._steps: list[_StepDefinition] = []

    def parameter_type(
        self, name: str, pattern: str
    ) -> Callable[[Callable[[str], Any]], Callable[[str], Any]]:
        def decorator(converter: Callable[[str], Any]) -> Callable[[str], Any]:
            self._param_types[name] = _ParameterType(name, pattern, converter)
            return converter

        return decorator

    def _register(
        self, keyword: str, expression: str
    ) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
        def decorator(func: Callable[..., Any]) -> Callable[..., Any]:
            regex, converters = self._compile_expression(expression)
            self._steps.append(
                _StepDefinition(
                    keyword=keyword,
                    raw_pattern=expression,
                    regex=regex,
                    converters=converters,
                    func=func,
                )
            )
            return func

        return decorator

    def given(self, expression: str) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
        return self._register("Given", expression)

    def when(self, expression: str) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
        return self._register("When", expression)

    def then(self, expression: str) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
        return self._register("Then", expression)

    def _compile_expression(
        self, expression: str
    ) -> tuple[re.Pattern[str], tuple[Callable[[str], Any], ...]]:
        if expression.startswith("^") and expression.endswith("$"):
            compiled = re.compile(expression)
            return compiled, tuple(str for _ in range(compiled.groups))

        parts: list[str] = ["^"]
        converters: list[Callable[[str], Any]] = []
        cursor = 0
        for match in re.finditer(r"\{([A-Za-z_][A-Za-z0-9_]*)\}", expression):
            parts.append(re.escape(expression[cursor : match.start()]))
            param_name = match.group(1)
            if param_name not in self._param_types:
                raise KeyError(f"Unknown parameter type: {{{param_name}}}")
            param = self._param_types[param_name]
            parts.append(f"({param.pattern})")
            converters.append(param.converter)
            cursor = match.end()
        parts.append(re.escape(expression[cursor:]))
        parts.append("$")
        return re.compile("".join(parts)), tuple(converters)

    def run_step(self, step: StepLine, context: ScenarioContext) -> None:
        for definition in self._steps:
            if definition.keyword != step.effective_keyword:
                continue
            match = definition.regex.match(step.text)
            if match is not None:
                args = [
                    converter(raw_value)
                    for converter, raw_value in zip(definition.converters, match.groups())
                ]
                definition.func(context, *args)
                return
        raise LookupError(
            f"No step definition matched: {step.effective_keyword} {step.text!r} "
            f"(line {step.line_number})"
        )


registry = StepRegistry()
parameter_type = registry.parameter_type
given = registry.given
when = registry.when
then = registry.then


def parse_feature_file(path: Path) -> list[Scenario]:
    """Parse a Gherkin ``.feature`` file into executable ``Scenario`` objects."""
    feature_name = path.stem
    feature_tags: list[str] = []
    pending_tags: list[str] = []
    scenarios: list[Scenario] = []

    current_name: str | None = None
    current_line = 0
    current_tags: list[str] = []
    current_steps: list[StepLine] = []
    last_effective_keyword = "Given"

    def flush_scenario() -> None:
        nonlocal current_name, current_steps, current_tags
        if current_name is not None:
            scenarios.append(
                Scenario(
                    feature_name=feature_name,
                    feature_file=path,
                    tags=tuple(current_tags),
                    name=current_name,
                    line_number=current_line,
                    steps=tuple(current_steps),
                )
            )
        current_name = None
        current_steps = []
        current_tags = []

    unsupported_prefixes = (
        "Background:",
        "Scenario Outline:",
        "Scenario Template:",
        "Examples:",
        "Rule:",
        "|",
        '"""',
        "```",
    )

    for line_no, raw_line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        stripped = raw_line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if stripped.startswith("@"):
            pending_tags.extend(stripped.split())
            continue
        if stripped.startswith(unsupported_prefixes):
            raise NotImplementedError(
                f"Unsupported Gherkin syntax at {path.name}:{line_no}: {stripped}"
            )
        if stripped.startswith("Feature:"):
            feature_name = stripped[len("Feature:") :].strip()
            feature_tags = pending_tags
            pending_tags = []
            continue
        if stripped.startswith("Scenario:"):
            flush_scenario()
            current_name = stripped[len("Scenario:") :].strip()
            current_line = line_no
            current_tags = [*feature_tags, *pending_tags]
            pending_tags = []
            last_effective_keyword = "Given"
            continue

        for keyword in ("Given", "When", "Then", "And", "But"):
            prefix = f"{keyword} "
            if stripped.startswith(prefix):
                if current_name is None:
                    raise ValueError(
                        f"Step outside Scenario at {path.name}:{line_no}: {stripped}"
                    )
                effective = last_effective_keyword if keyword in ("And", "But") else keyword
                last_effective_keyword = effective
                current_steps.append(
                    StepLine(
                        keyword=keyword,
                        effective_keyword=effective,
                        text=stripped[len(prefix) :].strip(),
                        line_number=line_no,
                    )
                )
                break

    flush_scenario()
    return scenarios


def load_all_scenarios(features_dir: Path) -> list[Scenario]:
    """Load all ``.feature`` files in sorted order."""
    scenarios: list[Scenario] = []
    for feature_file in sorted(features_dir.glob("*.feature")):
        scenarios.extend(parse_feature_file(feature_file))
    return scenarios


def run_scenario(scenario: Scenario) -> None:
    """Execute a single parsed scenario against the registered step definitions."""
    context = ScenarioContext()
    for step in scenario.steps:
        registry.run_step(step, context)


def load_step_modules() -> None:
    """Import parameter types first, then all step definition modules."""
    from . import feature_parameters  # noqa: F401
    from . import (  # noqa: F401
        checkout_rounding_steps,
        delivery_charge_steps,
        loyalty_expiry_steps,
        payment_option_steps,
        textbook_discount_steps,
    )


def run_cli(features_dir: Path | None = None, report_dir: Path | None = None) -> int:
    """Run all BDD scenarios from CLI and optionally write JSON/HTML reports."""
    load_step_modules()
    project_root = Path(__file__).resolve().parents[2]
    features_path = features_dir or (project_root / "features")
    scenarios = load_all_scenarios(features_path)

    results: list[dict[str, Any]] = []
    failures = 0

    current_feature: str | None = None
    for scenario in scenarios:
        if scenario.feature_name != current_feature:
            current_feature = scenario.feature_name
            tag_str = " ".join(scenario.tags)
            print(f"\n{tag_str}\nFeature: {scenario.feature_name}")
        print(f"  Scenario: {scenario.name}")

        step_records: list[dict[str, Any]] = []
        scenario_passed = True
        context = ScenarioContext()
        for step in scenario.steps:
            try:
                registry.run_step(step, context)
                print(f"    [PASS] {step.keyword} {step.text}")
                step_records.append(
                    {"keyword": step.keyword, "text": step.text, "status": "passed"}
                )
            except Exception as exc:  # noqa: BLE001
                scenario_passed = False
                failures += 1
                print(f"    [FAIL] {step.keyword} {step.text} -> {exc}")
                step_records.append(
                    {
                        "keyword": step.keyword,
                        "text": step.text,
                        "status": "failed",
                        "error": str(exc),
                    }
                )
                break

        results.append(
            {
                "feature": scenario.feature_name,
                "file": scenario.feature_file.name,
                "tags": list(scenario.tags),
                "scenario": scenario.name,
                "status": "passed" if scenario_passed else "failed",
                "steps": step_records,
            }
        )

    total = len(scenarios)
    passed = total - failures
    print(f"\nSummary: {passed}/{total} scenarios passed, {failures} failed.")

    if report_dir is not None:
        report_dir.mkdir(parents=True, exist_ok=True)
        (report_dir / "bdd-report.json").write_text(
            json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8"
        )
        rows = []
        for item in results:
            badge = "PASS" if item["status"] == "passed" else "FAIL"
            color = "#16a34a" if item["status"] == "passed" else "#dc2626"
            steps_html = "".join(
                f"<li><strong>{html.escape(s['keyword'])}</strong> {html.escape(s['text'])}</li>"
                for s in item["steps"]
            )
            rows.append(
                f"<tr><td>{html.escape(' '.join(item['tags']))}</td>"
                f"<td>{html.escape(item['feature'])}</td>"
                f"<td>{html.escape(item['scenario'])}<ul>{steps_html}</ul></td>"
                f"<td style='color:{color};font-weight:bold'>{badge}</td></tr>"
            )
        html_doc = (
            "<!DOCTYPE html><html lang='en'><head><meta charset='utf-8'>"
            "<title>CampusMart BDD Test Report</title>"
            "<style>body{font-family:system-ui,sans-serif;margin:2rem;}"
            "table{border-collapse:collapse;width:100%;}"
            "th,td{border:1px solid #ddd;padding:.6rem;text-align:left;vertical-align:top;}"
            "th{background:#f3f4f6;}ul{margin:.4rem 0 0 1.2rem;padding:0;}</style></head>"
            f"<body><h1>CampusMart BDD Test Report</h1>"
            f"<p><strong>{passed}/{total}</strong> scenarios passed.</p>"
            "<table><thead><tr><th>Tags</th><th>Feature</th><th>Scenario &amp; Steps</th>"
            f"<th>Status</th></tr></thead><tbody>{''.join(rows)}</tbody></table></body></html>"
        )
        (report_dir / "bdd-report.html").write_text(html_doc, encoding="utf-8")

    return 0 if failures == 0 else 1


if __name__ == "__main__":
    from tests.acceptance.gherkin_runner import run_cli as _run_cli

    raise SystemExit(_run_cli(report_dir=Path(__file__).resolve().parents[2] / "reports"))
