"""Synthetic safeguards for the optional observation replay."""
import unittest

import replicate as r
from test_protocol import fixture


class Consistency(unittest.TestCase):
    def setUp(self):
        self.schedule, _ = r.inputs()
        self.long = fixture(days=28)
        self.small = dict(fixture(days=7), captured_at=self.long['captured_at'])

    def results(self, *rows):
        comparisons, _ = r.outcomes(self.schedule, rows)
        return [v for v in comparisons if v['status'] != 'no observation supplied']

    def test_freeze_rejects_earlier_and_equal_instants_but_retains_totals(self):
        for key in ('short_at', 'post_at'):
            for instant in ('2027-01-01T05:06:57+00:00', '2026-12-01T17:00:00+08:00'):
                with self.subTest(key=key, instant=instant):
                    result, = self.results({**self.small, key: instant})
                    self.assertEqual(result['status'], 'release at or before evidence freeze')
                    self.assertIsNone(result['change_minutes_per_day'])
                    self.assertEqual(result['minutes_after'], self.small['minutes_after'])

    def test_immediately_after_freeze_is_possible(self):
        # These instants are still 31 December Pacific. Use an actual anchor,
        # rather than forcing the campaign back to its planned Singapore date.
        row = dict(fixture(days=7, shift=-23), short_at='2027-01-01T13:06:58+08:00',
                   post_at='2027-01-01T15:06:58+08:00')
        self.assertEqual(r.assess(row)[1], 'eligible')

    def test_conflicting_instants_rejected_for_each_component(self):
        for key, changed in [('short_at', '2027-01-23T20:00:01+08:00'),
                             ('post_at', '2027-01-23T22:01:00+08:00')]:
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, 'conflicting ' + key):
                self.results(self.long, {**fixture(days=14), key: changed})

    def test_equivalent_offsets_and_equal_totals_allowed(self):
        row = dict(self.small, short_at='2027-01-23T12:00:00+00:00',
                   post_at='2027-01-23T14:00:00+00:00')
        self.assertEqual([v['status'] for v in self.results(self.long, row)],
                         ['eligible', 'eligible'])

    def test_same_capture_rejects_decrease_on_either_side(self):
        # The intermediate horizon is absent. Capture offsets are different.
        for key in ('minutes_before', 'minutes_after'):
            row = {**self.small, key: '28.01', 'captured_at': '2027-02-26T01:30:00+00:00'}
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, key + ' for 7 days'):
                self.results(self.long, row)

    def test_no_assumption_across_revisions_or_cases(self):
        earlier = dict(fixture(days=7), minutes_before='180')
        other = dict(fixture('Hong Kong', days=14), minutes_after='215')
        self.assertEqual(other['captured_at'], self.long['captured_at'])
        self.assertTrue(all(v['status'] == 'eligible'
                            for v in self.results(earlier, self.long, other)))

    def test_missing_and_ineligible_rows_do_not_create_nested_conflicts(self):
        partial = dict(self.small, short_at='', minutes_after='55')
        unverified = dict(fixture(days=14), minutes_before='120',
                          captured_at=self.long['captured_at'], scope_and_coverage_verified='no')
        self.assertEqual([v['status'] for v in self.results(partial, unverified, self.long)],
                         ['missing release or capture evidence',
                          'failed or unverified scope_and_coverage_verified', 'eligible'])

    def test_middle_horizon_checked_even_with_longer_total_above_both(self):
        middle = dict(fixture(days=14), minutes_after='10', captured_at=self.long['captured_at'])
        with self.assertRaisesRegex(ValueError, '7 days exceeds 14 days'):
            self.results(self.long, middle, self.small)


if __name__ == '__main__':
    unittest.main()
