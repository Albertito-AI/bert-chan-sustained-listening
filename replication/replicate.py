"""Reproduce the planned calendar and check an optional aggregate snapshot offline."""
from __future__ import annotations

import argparse
import csv
from collections import defaultdict
from datetime import date, datetime, time, timedelta, timezone
from decimal import Decimal, InvalidOperation
from pathlib import Path
from statistics import median
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent
PT = ZoneInfo('America/Los_Angeles')
SGT = ZoneInfo('Asia/Singapore')
DAY = timedelta(days=1)
# The ledger still showed every Short as scheduled at this final Studio check.
EVIDENCE_FREEZE = datetime(2027, 1, 1, 13, 6, 57, tzinfo=SGT)
CLOSE_DATE = date(2027, 6, 18)
HORIZONS = (7, 14, 28)
RANGES = ('before_start_pt', 'before_end_pt', 'after_start_pt', 'after_end_pt')
FLAGS = ('publication_verified', 'links_verified', 'comments_off',
         'order_and_membership_stable', 'scope_and_coverage_verified')
FIELDS = ('case', 'days', 'short_at', 'post_at', 'captured_at', 'evidence_ref',
          *FLAGS, *RANGES, 'minutes_before', 'minutes_after', 'opener_change')


def read_table(path, required):
    with path.open(encoding='utf-8-sig', newline='') as file:
        reader = csv.DictReader(file)
        if reader.fieldnames != list(required):
            raise ValueError(f'{path.name}: incorrect header')
        for line, row in enumerate(reader, start=2):
            if None in row or None in row.values():
                raise ValueError(f'{path.name}: incorrect field count on line {line}')
            yield {key: value.strip() for key, value in row.items()}


def write_table(path, rows):
    with path.open('w', encoding='utf-8', newline='') as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def stamp(value):
    """Require an offset to avoid machine-local time."""
    parsed = datetime.fromisoformat(value)
    if parsed.utcoffset() is None:
        raise ValueError('Missing timestamp offset')
    return parsed


def periods(anchor, n):
    if n not in HORIZONS:
        raise ValueError('Unspecified horizon')
    return anchor - n * DAY, anchor - DAY, anchor + DAY, anchor + n * DAY


def closed_at(end):
    return datetime.combine(end + DAY, time.min, PT).astimezone(timezone.utc)


def elapsed_hours(start, end):
    return int((closed_at(end) - closed_at(start - DAY)).total_seconds() / 3600)


def first_review(end):
    threshold = closed_at(end).astimezone(SGT)
    review = datetime.combine(threshold.date(), time(9, 30), SGT)
    while review.weekday() != 4 or review < threshold:
        review += DAY
    return review


def inputs():
    schedule = {}
    for row in read_table(ROOT / 'bookings.csv',
                          ('case', 'short_sgt', 'post_sgt', 'tracks_at_booking')):
        name = row['case']
        short, post = [stamp(row[k]) for k in ('short_sgt', 'post_sgt')]
        if name in schedule or int(row['tracks_at_booking']) <= 0:
            raise ValueError('Duplicate case or invalid length')
        if post - short != timedelta(hours=2):
            raise ValueError('Planned releases are not two hours apart')
        if any(t.utcoffset() != timedelta(hours=8) for t in (short, post)):
            raise ValueError('Booking timestamps must be in Singapore time')
        anchor = post.astimezone(PT).date()
        if short.astimezone(PT).date() != anchor:
            raise ValueError('Split Pacific launch in planned schedule')
        schedule[name] = anchor
    moves = defaultdict(list)
    for row in read_table(ROOT / 'features.csv',
                          ('date_pt', 'opener_leaving', 'opener_entering', 'evidence')):
        for key, direction in (('opener_leaving', 'out'), ('opener_entering', 'in')):
            name = row[key]
            if name:
                if name not in schedule:
                    raise ValueError('Unknown opener')
                moves[name].append((date.fromisoformat(row['date_pt']), direction))
    return schedule, moves


def design(schedule, moves):
    windows, totals, shared = [], [], []
    for n in HORIZONS:
        used = defaultdict(list)
        affected = 0
        switch_dates = set()
        for name, anchor in schedule.items():
            b0, b1, a0, a1 = periods(anchor, n)
            for offset in range(-n, n + 1):
                if offset:
                    used[anchor + offset * DAY].append((name, offset))
            events = [(d, action) for d, action in sorted(moves[name])
                      if b0 <= d <= b1 or a0 <= d <= a1]
            affected += bool(events)
            switch_dates.update(d for d, _ in events)
            # A continuing feature is different from a switch inside either period.
            previous = [action for d, action in sorted(moves[name]) if d < b0]
            ongoing = bool(previous and previous[-1] == 'in')
            windows.append({
                'case': name, 'days': n, 'planned_anchor_pt': anchor,
                **dict(zip(RANGES, (b0, b1, a0, a1))),
                'before_hours': elapsed_hours(b0, b1), 'after_hours': elapsed_hours(a0, a1),
                'first_calendar_review_sgt': first_review(a1).isoformat(),
                'opener_already_featured_at_baseline_start': 'yes' if ongoing else 'no',
                'opener_switch_in_either_period': 'yes' if events else 'no',
                'switch_offsets_days': ' | '.join(f'{action} {(d-anchor).days:+d}'
                                                  for d, action in events),
            })
        for day, entries in sorted(used.items()):
            if len(entries) > 1:
                shared.append({'days': n, 'date_pt': day, 'cases_on_date': len(entries),
                               'case_and_relative_day': ' | '.join(
                                   f'{name} {offset:+d}' for name, offset in entries)})
        counts = [len(entries) for entries in used.values()]
        totals.append({'days': n, 'case_date_entries': sum(counts),
                       'distinct_dates_pt': len(used), 'dates_in_one_case': counts.count(1),
                       'dates_in_two_cases': counts.count(2), 'dates_in_three_cases': counts.count(3),
                       'dates_in_four_cases': counts.count(4),
                       'shared_dates': sum(c > 1 for c in counts),
                       'repeat_entries_after_first': sum(counts) - len(counts),
                       'cases_with_opener_switch': affected,
                       'distinct_switch_dates': len(switch_dates)})
    return windows, totals, shared


def minutes(text):
    if not text:
        return None
    try:
        x = Decimal(text)
    except InvalidOperation:
        raise ValueError('Invalid minute total') from None
    if not x.is_finite() or x < 0:
        raise ValueError('Minute totals must be finite and non-negative')
    return x


def assess(row):
    """Conditional on the analyst's verification. No booking time is used here."""
    n = int(row['days'])
    if n not in HORIZONS:
        raise ValueError('Unspecified horizon')
    for key in (*FLAGS, 'opener_change'):
        if row[key] not in ('', 'yes', 'no'):
            raise ValueError(f'{key}: expected yes, no or blank')
    before, after = minutes(row['minutes_before']), minutes(row['minutes_after'])
    releases = [stamp(row[k]) if row[k] else None for k in ('short_at', 'post_at')]
    if any(t is not None and t <= EVIDENCE_FREEZE for t in releases):
        return None, 'release at or before evidence freeze'
    if None in releases or not row['captured_at'] or not row['evidence_ref']:
        return None, 'missing release or capture evidence'
    short, post = releases
    captured = stamp(row['captured_at'])
    anchor = post.astimezone(PT).date()
    if short.astimezone(PT).date() != anchor:
        return None, 'different Pacific dates'
    if short >= post:
        return None, 'incorrect release order'
    if captured.astimezone(SGT).date() > CLOSE_DATE:
        return None, 'after review cut-off'
    expected = periods(anchor, n)
    if captured < closed_at(expected[-1]):
        return None, 'follow-up incomplete'
    if tuple(row[k] for k in RANGES) != tuple(t.isoformat() for t in expected):
        return None, 'mismatched reporting dates'
    for key in FLAGS:
        if row[key] != 'yes':
            return None, 'failed or unverified ' + key
    if before is None or after is None:
        return None, 'unavailable totals'
    return (after - before) / n, 'eligible'


def outcomes(schedule, snapshots):
    observations = {}
    releases = {}
    for row in snapshots:
        key = (row['case'], int(row['days']))
        if key[0] not in schedule or key[1] not in HORIZONS or key in observations:
            raise ValueError('Unknown or duplicate case and horizon')
        # A case has one release per component, even across separate captures.
        for component in ('short_at', 'post_at'):
            if row[component]:
                instant = stamp(row[component])
                earlier, horizon = releases.setdefault((key[0], component), (instant, key[1]))
                if instant != earlier:
                    raise ValueError(f'{key[0]}: conflicting {component} across '
                                     f'{horizon}- and {key[1]}-day records')
        observations[key] = row
    output = []
    previous = {}
    for n in HORIZONS:
        for name in schedule:
            row = observations.get((name, n))
            value, reason = assess(row) if row else (None, 'no observation supplied')
            # Eligible rows attest to the same case-specific playlist and measure.
            # Different capture instants may reflect later platform revisions.
            if reason == 'eligible':
                snapshot = (name, stamp(row['captured_at']))
                if snapshot in previous:
                    smaller, prior = previous[snapshot]
                    for field in ('minutes_before', 'minutes_after'):
                        if minutes(prior[field]) > minutes(row[field]):
                            raise ValueError(f'{name}: {field} for {smaller} days exceeds '
                                             f'{n} days at the same capture')
                previous[snapshot] = (n, row)
            output.append({'case': name, 'days': n, 'status': reason,
                           'minutes_before': row['minutes_before'] if row else None,
                           'minutes_after': row['minutes_after'] if row else None,
                           'change_minutes_per_day': value,
                           'opener_change_verified': row['opener_change'] if row else None})
    summary = []
    for label, restriction in (('all', False), ('verified no opener switch', True)):
        values = [r['change_minutes_per_day'] for r in output
                  if r['days'] == 14 and r['status'] == 'eligible'
                  and (not restriction or r['opener_change_verified'] == 'no')]
        summary.append({'primary_sample': label, 'planned_cases': len(schedule),
                        'usable_pairs': len(values),
                        'median_change_minutes_per_day': median(values) if len(values) >= 2 else None})
    return output, summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--observations', type=Path, default=ROOT / 'observations.csv')
    parser.add_argument('--out', type=Path, default=ROOT / 'tables')
    args = parser.parse_args()
    if args.observations.resolve() != (ROOT / 'observations.csv').resolve() and (
            args.out.resolve() == (ROOT / 'tables').resolve() or args.out.exists()):
        parser.error('Choose a fresh --out directory for any new snapshot')
    try:
        schedule, moves = inputs()
        windows, totals, shared = design(schedule, moves)
        rows, summary = outcomes(schedule, read_table(args.observations, FIELDS))
    except ValueError as error:
        parser.error(str(error))
    args.out.mkdir(parents=True, exist_ok=True)
    for name, data in (('planned_windows', windows), ('overlap', totals),
                       ('shared_dates', shared), ('comparisons', rows),
                       ('primary_summary', summary)):
        write_table(args.out / f'{name}.csv', data)


if __name__ == '__main__':
    main()
