import unittest

from forja.quota.model import (EXIT_INSUFFICIENT, EXIT_OK, EXIT_UNKNOWN, Observation, Window,
                               check, evaluate, label_for)

NOW = 1_800_000_000


def obs(windows, observed_at=NOW - 60, blocked=None):
    return Observation(provider="codex", source="test", observed_at=observed_at,
                       windows=windows, blocked=blocked)


def win(used, resets_in=3600, observed_at=NOW - 60, wid="codex:primary", minutes=300):
    return Window(id=wid, used_percent=used, resets_at=NOW + resets_in,
                  duration_minutes=minutes, observed_at=observed_at)


class EvaluateTest(unittest.TestCase):
    def test_no_observation_is_unknown_never_available(self):
        report = evaluate(Observation("claude", "test", None), NOW, 30, 0)
        self.assertEqual(report["freshness"], "unknown")
        self.assertEqual(report["availability"], "unknown")
        self.assertEqual(report["windows"], [])
        self.assertEqual(check(report)[0], EXIT_UNKNOWN)

    def test_fresh_and_available(self):
        report = evaluate(obs([win(20), win(40, wid="codex:secondary", minutes=10080)]), NOW, 30, 10)
        self.assertEqual(report["freshness"], "fresh")
        self.assertEqual(report["availability"], "available")
        self.assertEqual([w["remaining_percent"] for w in report["windows"]], [80.0, 60.0])
        self.assertEqual([w["label"] for w in report["windows"]], ["5h", "7d"])
        self.assertEqual(check(report)[0], EXIT_OK)

    def test_stale_observation_is_not_accepted(self):
        report = evaluate(obs([win(10)], observed_at=NOW - 31 * 60), NOW, 30, 0)
        self.assertEqual(report["freshness"], "stale")
        self.assertEqual(check(report)[0], EXIT_UNKNOWN)

    def test_reset_passed_is_not_assumed_restored(self):
        w = win(95, resets_in=-10, observed_at=NOW - 3600)
        report = evaluate(obs([w], observed_at=NOW - 60), NOW, 30, 0)
        self.assertTrue(report["windows"][0]["reset_passed"])
        self.assertIsNone(report["windows"][0]["remaining_percent"])
        self.assertEqual(report["availability"], "unknown")

    def test_observation_after_reset_is_valid(self):
        w = win(5, resets_in=-10, observed_at=NOW)  # observed after the reset instant
        report = evaluate(obs([w]), NOW, 30, 0)
        self.assertFalse(report["windows"][0]["reset_passed"])

    def test_exhausted_window(self):
        report = evaluate(obs([win(100), win(30, wid="codex:secondary")]), NOW, 30, 10)
        self.assertEqual(report["availability"], "exhausted")
        self.assertEqual(check(report)[0], EXIT_INSUFFICIENT)

    def test_exhausted_beats_unknown_window(self):
        stale_reset = win(50, resets_in=-10, observed_at=NOW - 3600, wid="codex:primary")
        weekly_full = win(100, resets_in=86400, wid="codex:secondary")
        report = evaluate(obs([stale_reset, weekly_full]), NOW, 30, 10)
        self.assertEqual(report["availability"], "exhausted")

    def test_blocked_by_provider(self):
        report = evaluate(obs([win(50)], blocked=True), NOW, 30, 0)
        self.assertEqual(report["availability"], "exhausted")

    def test_blocked_with_reset_passed_becomes_unknown(self):
        w = win(100, resets_in=-5, observed_at=NOW - 3600)
        report = evaluate(obs([w], blocked=True), NOW, 30, 0)
        self.assertEqual(report["availability"], "unknown")

    def test_qa_reserve(self):
        report = evaluate(obs([win(90), win(20, wid="codex:secondary")]), NOW, 30, 10)
        self.assertEqual(report["availability"], "reserve")
        self.assertEqual(check(report)[0], EXIT_INSUFFICIENT)
        self.assertEqual(check(report, allow_reserve=True)[0], EXIT_OK)

    def test_missing_used_percent_is_unknown(self):
        report = evaluate(obs([win(None)]), NOW, 30, 0)
        self.assertIsNone(report["windows"][0]["remaining_percent"])
        self.assertEqual(report["availability"], "unknown")

    def test_variable_number_of_windows(self):
        three = [win(10, wid="a"), win(20, wid="b", minutes=60), win(30, wid="c", minutes=None)]
        report = evaluate(obs(three), NOW, 30, 0)
        self.assertEqual(len(report["windows"]), 3)
        self.assertEqual(label_for(three[1]), "1h")
        self.assertEqual(label_for(three[2]), "c")


if __name__ == "__main__":
    unittest.main()
