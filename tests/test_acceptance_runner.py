"""Unit tests for the Gherkin runner parser guards and parameter converters."""

from pathlib import Path
import tempfile
import unittest

from campusmart import ProductCategory, ShopperRole
from tests.acceptance import feature_parameters
from tests.acceptance.gherkin_runner import parse_feature_file


class TestAcceptanceRunner(unittest.TestCase):
    def _parse_temp_feature(self, content: str):
        with tempfile.TemporaryDirectory() as tmpdir:
            feature_path = Path(tmpdir) / "sample.feature"
            feature_path.write_text(content, encoding="utf-8")
            return parse_feature_file(feature_path)

    def test_rejects_unsupported_gherkin_keywords(self) -> None:
        unsupported_samples = [
            "Feature: F\n  Background:\n    Given something\n",
            "Feature: F\n  Scenario Outline: O\n    Given <x>\n",
            "Feature: F\n  Scenario Template: T\n    Given <x>\n",
            "Feature: F\n  Scenario: S\n    Given x\n  Examples:\n    | x |\n",
            "Feature: F\n  Rule: R\n    Scenario: S\n      Given x\n",
            "Feature: F\n  Scenario: S\n    Given table\n      | col |\n",
            'Feature: F\n  Scenario: S\n    Given doc\n      """\n      text\n      """\n',
            "Feature: F\n  Scenario: S\n    Given doc\n      ```\n      text\n      ```\n",
        ]
        for content in unsupported_samples:
            with self.subTest(content=content):
                with self.assertRaises(NotImplementedError):
                    self._parse_temp_feature(content)

    def test_rejects_orphan_steps_outside_scenario(self) -> None:
        for keyword in ("Given", "When", "Then", "And", "But"):
            with self.subTest(keyword=keyword):
                with self.assertRaises(ValueError):
                    self._parse_temp_feature(f"Feature: F\n  {keyword} an orphan step\n")

    def test_feature_parameters_include_customer_and_snack(self) -> None:
        self.assertEqual(
            feature_parameters.parse_shopper_role("a customer"),
            ShopperRole.CUSTOMER,
        )
        self.assertEqual(
            feature_parameters.parse_product_category("a snack"),
            ProductCategory.SNACK,
        )


if __name__ == "__main__":
    unittest.main()
