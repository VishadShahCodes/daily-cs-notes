"""Unit testing with Python's built-in unittest module.

We test a small function, then run the same tests against a buggy version
to show that good tests actually catch mistakes.

Run: python notes/003-unit-testing-unittest/example.py
"""

import io
import unittest


def apply_discount(price: float, percent: float) -> float:
    """Return price after a percent discount, rounded to 2 decimals."""
    if price < 0:
        raise ValueError("price must be non-negative")
    if not 0 <= percent <= 100:
        raise ValueError("percent must be between 0 and 100")
    return round(price * (1 - percent / 100), 2)


def buggy_discount(price: float, percent: float) -> float:
    """Looks fine at a glance: forgets validation and subtracts the raw percent."""
    return round(price - percent, 2)


class TestApplyDiscount(unittest.TestCase):
    # The function under test. A subclass can swap it to test another version.
    func = staticmethod(apply_discount)

    def setUp(self) -> None:
        # Runs before every test method: a fresh fixture each time.
        self.price = 80.0

    def test_typical_discount(self) -> None:  # Arrange, Act, Assert
        result = self.func(self.price, 25)
        self.assertEqual(result, 60.0)

    def test_zero_percent_changes_nothing(self) -> None:
        self.assertEqual(self.func(self.price, 0), self.price)

    def test_full_discount_is_free(self) -> None:
        self.assertEqual(self.func(self.price, 100), 0.0)

    def test_rounds_to_cents(self) -> None:
        self.assertAlmostEqual(self.func(9.99, 10), 8.99, places=2)

    def test_rejects_bad_percent(self) -> None:
        with self.assertRaises(ValueError):
            self.func(self.price, 150)

    def test_rejects_negative_price(self) -> None:
        with self.assertRaises(ValueError):
            self.func(-5, 10)

    def test_many_cases_with_subtest(self) -> None:
        cases = [(100, 50, 50.0), (200, 10, 180.0), (10, 100, 0.0)]
        for price, percent, expected in cases:
            with self.subTest(price=price, percent=percent):
                self.assertEqual(self.func(price, percent), expected)


class TestBuggyDiscount(TestApplyDiscount):
    func = staticmethod(buggy_discount)


def run(case: type[unittest.TestCase]) -> unittest.TestResult:
    suite = unittest.TestLoader().loadTestsFromTestCase(case)
    # Send the runner's report to a buffer so our own output stays short.
    return unittest.TextTestRunner(stream=io.StringIO(), verbosity=0).run(suite)


if __name__ == "__main__":
    good = run(TestApplyDiscount)
    print(f"correct version: ran {good.testsRun}, "
          f"failures {len(good.failures)}, errors {len(good.errors)}")
    assert good.testsRun == 7
    assert good.wasSuccessful()

    bad = run(TestBuggyDiscount)
    # A failing subTest is reported on its own, so map each failure back to
    # the test method it came from (a subTest's test_case is the parent).
    failed = sorted({getattr(t, "test_case", t)._testMethodName
                     for t, _ in bad.failures})
    print(f"buggy version:   ran {bad.testsRun}, "
          f"{len(failed)} of {bad.testsRun} test methods failed")
    print("  caught by:", ", ".join(failed))
    assert not bad.wasSuccessful()
    assert len(failed) == 6
    # Only the zero-percent test passes by luck: 80 - 0 == 80.
    assert "test_zero_percent_changes_nothing" not in failed
    assert "test_rejects_bad_percent" in failed
    assert "test_typical_discount" in failed

    print("all checks passed")
