"""Synthetic test fixtures only. No listener or campaign outcome data."""
import csv
import unittest
from datetime import date
from decimal import Decimal

import replicate as r


def fixture(case='After Midnight', days=14, shift=0):
    """Synthetic aggregate totals test arithmetic. Never use as observations."""
    with (r.ROOT / 'bookings.csv').open(encoding='utf-8') as file:
        plan = next(d for d in csv.DictReader(file) if d['case'] == case)
    short = r.stamp(plan['short_sgt']) + shift * r.DAY
    post = r.stamp(plan['post_sgt']) + shift * r.DAY
    anchor = post.astimezone(r.PT).date()
    periods = r.periods(anchor, days)
    return {'case': case, 'days': str(days), 'short_at': short.isoformat(),
            'post_at': post.isoformat(), 'captured_at': r.first_review(periods[-1]).isoformat(),
            'evidence_ref': 'synthetic', **dict.fromkeys(r.FLAGS, 'yes'),
            **dict(zip(r.RANGES, map(str, periods))),
            'minutes_before': '28', 'minutes_after': '14', 'opener_change': 'no'}


class Protocol(unittest.TestCase):
    def setUp(self):
        self.schedule, self.moves = r.inputs()
        self.windows, self.totals, self.shared = r.design(self.schedule, self.moves)

    def test_calendar(self):
        self.assertEqual(len(self.windows), 12)
        self.assertEqual([w['first_calendar_review_sgt'][5:10] for w in self.windows],
                         ['02-05', '02-19', '03-19', '05-28',
                          '02-12', '02-26', '03-26', '06-04',
                          '02-26', '03-12', '04-09', '06-18'])
        for w in self.windows:
            b0, b1, a0, a1 = [w[k] for k in r.RANGES]
            review = r.stamp(w['first_calendar_review_sgt'])
            self.assertEqual((b1 - b0).days + 1, w['days'])
            self.assertEqual((a1 - a0).days + 1, w['days'])
            self.assertEqual(b1 + 2 * r.DAY, a0)
            self.assertEqual(review.weekday(), 4)
            self.assertLess(review - 7 * r.DAY, r.closed_at(a1))
            self.assertGreaterEqual(review, r.closed_at(a1))

    def test_italy_midnight_and_pacific_clock(self):
        self.assertEqual(self.schedule['Italy'], date(2027, 5, 15))
        for w in self.windows:
            self.assertEqual(w['before_hours'], 24 * w['days'])
            self.assertEqual(w['after_hours'], 24 * w['days'] - int(w['case'] == 'Malaysia'))

    def test_overlap(self):
        self.assertEqual([d['distinct_dates_pt'] for d in self.totals], [55, 99, 155])
        self.assertEqual([d['shared_dates'] for d in self.totals], [1, 13, 55])
        self.assertEqual([d['dates_in_three_cases'] for d in self.totals], [0, 0, 14])
        self.assertEqual([d['date_pt'] for d in self.shared if d['days'] == 14],
                         [date(2027, 1, 24) + i * r.DAY for i in range(13)])
        for row in self.totals:
            self.assertEqual(row['case_date_entries'], 8 * row['days'])
            self.assertEqual(row['case_date_entries'],
                             row['dates_in_one_case'] + 2 * row['dates_in_two_cases'] +
                             3 * row['dates_in_three_cases'] + 4 * row['dates_in_four_cases'])

    def test_feature_changes(self):
        self.assertEqual([d['cases_with_opener_switch'] for d in self.totals], [2, 4, 4])
        self.assertEqual([d['distinct_switch_dates'] for d in self.totals], [2, 3, 6])
        self.assertEqual([w['switch_offsets_days'] for w in self.windows if w['days'] == 14],
                         ['out +12', 'in -2', 'in -3', 'in -9'])
        continuing = [w['case'] for w in self.windows if w['days'] == 7
                      and w['opener_already_featured_at_baseline_start'] == 'yes']
        self.assertEqual(continuing, ['After Midnight', 'Italy'])

    def test_no_observed_figures(self):
        rows, summary = r.outcomes(self.schedule, r.read_table(r.ROOT / 'observations.csv', r.FIELDS))
        self.assertEqual(len(rows), 12)
        self.assertTrue(all(row['change_minutes_per_day'] is None for row in rows))
        self.assertTrue(all(row['usable_pairs'] == 0 for row in summary))
        self.assertTrue(all(row['median_change_minutes_per_day'] is None for row in summary))

    def test_seconds_and_offsets(self):
        self.assertRaises(ValueError, r.stamp, '2027-01-23T10:00')
        self.assertIsNone(r.assess(dict(fixture(), short_at=''))[0])
        self.assertIsNone(r.assess(dict(fixture(), short_at='2027-01-22T20:00:00+08:00'))[0])
        self.assertIsNone(r.assess(dict(fixture(), short_at='2027-01-23T23:00:00+08:00'))[0])

    def test_reanchor(self):
        late = fixture(shift=1)
        self.assertEqual(r.assess(late), (Decimal('-1'), 'eligible'))
        late['before_start_pt'] = fixture()['before_start_pt']
        self.assertEqual(r.assess(late), (None, 'mismatched reporting dates'))

    def test_calendar_close(self):
        before = '2027-02-07T15:59:59+08:00'
        after = '2027-02-07T16:00:00+08:00'
        self.assertIsNone(r.assess(dict(fixture(), captured_at=before))[0])
        self.assertEqual(r.assess(dict(fixture(), captured_at=after))[0], Decimal('-1'))
        self.assertIsNone(r.assess(fixture('Italy', 28, shift=7))[0])

    def test_fail_closed(self):
        for key in (*r.FLAGS, 'evidence_ref', 'post_at', 'before_end_pt', 'after_start_pt',
                    'minutes_before', 'minutes_after'):
            self.assertIsNone(r.assess({**fixture(), key: ''})[0], key)
        for key in r.FLAGS:
            self.assertIsNone(r.assess({**fixture(), key: 'no'})[0], key)

    def test_minute_totals(self):
        for invalid in ('-2', 'NaN', 'inf', 'unknown'):
            self.assertRaises(ValueError, r.minutes, invalid)
        self.assertEqual(r.assess(dict(fixture(), minutes_before='0', minutes_after='0'))[0], 0)
        self.assertEqual(r.assess(dict(fixture(), minutes_before='10.5'))[0], Decimal('.25'))
        self.assertEqual(r.assess(fixture(days=7))[0], -2)

    def test_unique_rows(self):
        self.assertRaises(ValueError, r.outcomes, self.schedule, [fixture(), fixture()])
        self.assertRaises(ValueError, r.outcomes, self.schedule, [dict(fixture(), case='Other')])
        self.assertRaises(ValueError, r.outcomes, self.schedule, [dict(fixture(), days='10')])

    def test_sensitivity_and_minimum(self):
        pool = [fixture(), dict(fixture('Hong Kong'), minutes_after='56', opener_change='yes'),
                dict(fixture('Malaysia'), minutes_after='98', opener_change=''), fixture(days=7)]
        _, summary = r.outcomes(self.schedule, pool)
        self.assertEqual(summary[0]['usable_pairs'], 3)
        self.assertEqual(summary[0]['median_change_minutes_per_day'], 2)
        self.assertEqual(summary[1]['usable_pairs'], 1)
        self.assertIsNone(summary[1]['median_change_minutes_per_day'])
        _, summary = r.outcomes(self.schedule, pool[:2])
        self.assertEqual(summary[0]['median_change_minutes_per_day'], Decimal('.5'))


if __name__ == '__main__':
    unittest.main()
