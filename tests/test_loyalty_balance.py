"""Unit tests for LoyaltyBalance."""

from datetime import date, datetime
import unittest

from campusmart import LoyaltyBalance


class TestLoyaltyBalance(unittest.TestCase):
    def test_points_remain_expired_after_the_twelve_month_anniversary(self) -> None:
        self.assertEqual(
            LoyaltyBalance.available_points(
                120, False, date(2025, 2, 10), date(2026, 2, 11)
            ),
            0,
        )

    def test_leap_day_activity_expires_on_the_last_day_of_the_anniversary_month(self) -> None:
        last_activity = date(2024, 2, 29)
        self.assertEqual(
            LoyaltyBalance.available_points(120, False, last_activity, date(2025, 2, 27)),
            120,
        )
        self.assertEqual(
            LoyaltyBalance.available_points(120, False, last_activity, date(2025, 2, 28)),
            0,
        )

    def test_rejects_negative_points_and_inverted_dates(self) -> None:
        with self.assertRaises(ValueError):
            LoyaltyBalance.available_points(-1, False, date(2025, 1, 1), date(2025, 6, 1))
        with self.assertRaises(ValueError):
            LoyaltyBalance.available_points(100, False, date(2026, 1, 1), date(2025, 1, 1))

    def test_rejects_invalid_types_including_bool_points_and_datetime_dates(self) -> None:
        for bad_points in (True, 10.5, "100", None):
            with self.subTest(bad_points=bad_points):
                with self.assertRaises(TypeError):
                    LoyaltyBalance.available_points(
                        bad_points, False, date(2025, 1, 1), date(2025, 6, 1)  # type: ignore[arg-type]
                    )

        for bad_alumni in (1, 0, "false", None):
            with self.subTest(bad_alumni=bad_alumni):
                with self.assertRaises(TypeError):
                    LoyaltyBalance.available_points(
                        100, bad_alumni, date(2025, 1, 1), date(2025, 6, 1)  # type: ignore[arg-type]
                    )

        with self.assertRaises(TypeError):
            LoyaltyBalance.available_points(
                100, False, datetime(2025, 1, 1, 9, 0), date(2025, 6, 1)
            )
        with self.assertRaises(TypeError):
            LoyaltyBalance.available_points(
                100, False, date(2025, 1, 1), datetime(2025, 6, 1, 9, 0)
            )


if __name__ == "__main__":
    unittest.main()
