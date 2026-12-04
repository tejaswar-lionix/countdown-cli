import unittest

from duration import breakdown, format_duration, parse_duration


class DurationTests(unittest.TestCase):
    def test_parse_duration(self):
        self.assertEqual(parse_duration("1h30m"), 5400)
        self.assertEqual(parse_duration("45s"), 45)
        self.assertEqual(parse_duration("2m 5s"), 125)
        self.assertEqual(parse_duration("1h2m3s"), 3723)

    def test_parse_rejects_invalid(self):
        for text in ("", "1h30", "90s", "abc", "1x"):
            with self.assertRaises(ValueError):
                parse_duration(text)

    def test_breakdown(self):
        self.assertEqual(breakdown(3723), {"hours": 1, "minutes": 2, "seconds": 3})
        with self.assertRaises(ValueError):
            breakdown(-1)

    def test_format_duration(self):
        self.assertEqual(format_duration(0), "0s")
        self.assertEqual(format_duration(5400), "1h 30m")
        self.assertEqual(format_duration(125), "2m 5s")


class FormatLongTests(unittest.TestCase):
    def test_zero(self):
        from duration import format_long

        self.assertEqual(format_long(0), "0 seconds")

    def test_single_unit(self):
        from duration import format_long

        self.assertEqual(format_long(3600), "1 hour")
        self.assertEqual(format_long(60), "1 minute")
        self.assertEqual(format_long(1), "1 second")

    def test_multiple_units(self):
        from duration import format_long

        self.assertEqual(
            format_long(93784),
            "1 day 2 hours 3 minutes 4 seconds",
        )
        self.assertEqual(format_long(90061), "1 day 1 hour 1 minute 1 second")

    def test_negative_raises(self):
        from duration import format_long

        with self.assertRaises(ValueError):
            format_long(-1)


class SumDurationsTests(unittest.TestCase):
    def test_mixed_durations_sum(self):
        from duration import sum_durations

        self.assertEqual(sum_durations(["1h30m", "45s", "2m 5s"]), 5570)

    def test_empty_raises(self):
        from duration import sum_durations

        with self.assertRaises(ValueError):
            sum_durations([])

    def test_single_value(self):
        from duration import sum_durations

        self.assertEqual(sum_durations(["1h2m3s"]), 3723)

    def test_invalid_raises(self):
        from duration import sum_durations

        with self.assertRaises(ValueError):
            sum_durations(["1h", "bad"])


class ClockTests(unittest.TestCase):
    def test_parse_clock(self):
        from duration import parse_clock

        self.assertEqual(parse_clock("00:00:00"), 0)
        self.assertEqual(parse_clock("01:02:03"), 3723)
        self.assertEqual(parse_clock("25:00:00"), 90000)

    def test_parse_clock_rejects_invalid(self):
        from duration import parse_clock

        for text in ("", "1:2:3", "01:02", "01:02:03:04", "aa:bb:cc", "00:60:00", "00:00:60"):
            with self.assertRaises(ValueError):
                parse_clock(text)

    def test_format_clock(self):
        from duration import format_clock

        self.assertEqual(format_clock(0), "00:00:00")
        self.assertEqual(format_clock(3723), "01:02:03")

    def test_format_clock_rejects_negative(self):
        from duration import format_clock

        with self.assertRaises(ValueError):
            format_clock(-1)


class RemainingUntilTests(unittest.TestCase):
    def test_future_target_returns_exact_seconds(self):
        from datetime import datetime

        from duration import remaining_until

        now = datetime(2026, 11, 16, 17, 0, 0)
        self.assertEqual(
            remaining_until("2026-11-16T18:00:00", now),
            3600,
        )

    def test_past_target_returns_zero(self):
        from datetime import datetime

        from duration import remaining_until

        now = datetime(2026, 11, 16, 18, 0, 0)
        self.assertEqual(remaining_until("2026-11-16T17:00:00", now), 0)

    def test_date_only_target_is_midnight(self):
        from datetime import datetime

        from duration import remaining_until

        now = datetime(2026, 11, 15, 22, 0, 0)
        self.assertEqual(remaining_until("2026-11-16", now), 7200)

    def test_malformed_target_raises(self):
        from duration import remaining_until

        with self.assertRaises(ValueError):
            remaining_until("not-a-date")


class FormatRemainingTests(unittest.TestCase):
    def test_formats_remaining_time(self):
        from datetime import datetime

        from duration import format_remaining

        now = datetime(2026, 11, 16, 8, 30)
        self.assertEqual(format_remaining("2026-11-16T10:00:00", now), "1h 30m")

    def test_returns_zero_after_target(self):
        from datetime import datetime

        from duration import format_remaining

        now = datetime(2026, 11, 16, 12, 0)
        self.assertEqual(format_remaining("2026-11-16T10:00:00", now), "0s")


class ProgressBetweenTests(unittest.TestCase):
    def test_halfway_point(self):
        from datetime import datetime

        from duration import progress_between

        start = "2026-11-16T10:00:00"
        end = "2026-11-16T12:00:00"
        now = datetime(2026, 11, 16, 11, 0, 0)
        self.assertEqual(progress_between(start, end, now), 50.0)

    def test_before_start(self):
        from datetime import datetime

        from duration import progress_between

        start = "2026-11-16T10:00:00"
        end = "2026-11-16T12:00:00"
        now = datetime(2026, 11, 16, 9, 0, 0)
        self.assertEqual(progress_between(start, end, now), 0.0)

    def test_after_end(self):
        from datetime import datetime

        from duration import progress_between

        start = "2026-11-16T10:00:00"
        end = "2026-11-16T12:00:00"
        now = datetime(2026, 11, 16, 13, 0, 0)
        self.assertEqual(progress_between(start, end, now), 100.0)

    def test_end_not_after_start_raises(self):
        from duration import progress_between

        with self.assertRaises(ValueError):
            progress_between("2026-11-16T12:00:00", "2026-11-16T12:00:00")
        with self.assertRaises(ValueError):
            progress_between("2026-11-16T12:00:00", "2026-11-16T10:00:00")

    def test_invalid_input_raises(self):
        from duration import progress_between

        with self.assertRaises(ValueError):
            progress_between("not-a-date", "2026-11-16T12:00:00")
        with self.assertRaises(ValueError):
            progress_between("2026-11-16T10:00:00", "not-a-date")


if __name__ == "__main__":
    unittest.main()
