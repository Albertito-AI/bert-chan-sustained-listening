# From Discovery to Sustained Listening

**Albert Tan Sin Hon · Reproduction materials · Design snapshot, 1 January 2027**

The question is whether daily watch minutes recorded inside each of four specified playlists differ between two equal periods around release. The reproducible findings here concern the calendar. No campaign had reached its release date at the snapshot. The archive contains no listener records, account identifiers, unpublished links, authorisations or campaign outcome totals. Run it offline.

## Reproduce the tables

Use Python 3.11 or newer with a system IANA time-zone database containing `Asia/Singapore` and `America/Los_Angeles`. The scripts use only the Python standard library. From the extracted directory, run

```sh
python3 -B -m unittest -v
python3 -B replicate.py --out reproduced
python3 -B schedule_stress.py --out reproduced
```

The 23 tests cover design arithmetic and consistency. The synthetic minute totals in the unit tests never enter the published tables. Compare the seven CSV files in `reproduced` with `tables`. Calling `replicate.py` without arguments regenerates the supplied `tables` in place. Files use UTF-8, comma delimiters, ISO dates and timestamps with offsets. The computations use Pacific civil days and Singapore civil time.

## Evidence and scope

The extracted calendar inputs come from Albert Tan Sin Hon’s original nine-page working draft and the associated implementation ledger of 1 January 2027. The section references immediately below refer to that original draft. See pages 7–14 of the [expanded public edition](https://doi.org/10.5281/zenodo.25858914) for the released design and analyses. The companion covers the four paired campaigns. It does not pool the trailer, either destination of the trailer or any other study.

| Input | Source in the working paper | Interpretation |
|---|---|---|
| `bookings.csv` | Section 3, Table 1 | Planned Short and post timestamps in Singapore, with playlist sizes at booking |
| `features.csv` | Sections 3 and 6 | Initial Home placement on 31 December 2026 Pacific, then planned feature changes. A blank side means no opener of these four cases is coded on that side. A different Italian recording due in April is outside this opener definition. |
| `observations.csv` | Sections 4 to 8 | Header only. No observed release or outcome is supplied. |

The schedule is a fixed reconstruction. Planned changes remain conditional. A blank entry in the opener schedule does not establish that the channel has no feature. Feature dates are examined at day resolution, with no fractional-day correction.

## Figure data

| Generated file | Unit and use |
|---|---|
| `tables/planned_windows.csv` | One row per case and horizon. Dates are inclusive. Offsets from scheduled post day are signed, with **in** for placement and **out** for removal. |
| `tables/shared_dates.csv` | One row per Pacific date used by at least two cases at that horizon, showing the signed relative day for each. |
| `tables/overlap.csv` | Three rows, one per horizon, counting entries, distinct dates, date multiplicity and switch exposure. |
| `tables/comparisons.csv` | One row per case and horizon, including exclusions. Outcome cells are empty at the design snapshot. |
| `tables/calendar_stress.csv` | Five alternatives for the Hong Kong date, including the original booking. Only the rows marked hypothetical move a date. |
| `tables/contrast_weights.csv` | Exact fractional weights of the thirteen common dates for After Midnight, Hong Kong and their difference. |
| `tables/primary_summary.csv` | The 14-day sample and a sensitivity subset requiring verified absence of opener changes. Zero usable pairs counts the available comparisons. An empty median means unavailable. |

For each case let D be its scheduled post date converted to Pacific time. A horizon of n includes D − n through D − 1 and D + 1 through D + n. A case excludes its own D. Another campaign’s D may still lie inside its windows. At Friday 09:30 Singapore time the last included day must already have ended in California. This calendar rule gives the earliest planned review and says nothing about reporting delays.

| Dates on each side | Case-date entries | Distinct dates | Shared dates | Cases with an opener change |
|---|---:|---:|---:|---:|
| 7 | 56 | 55 | 1 | 2 of 4 |
| 14 | 112 | 99 | 13 | 4 of 4 |
| 28 | 224 | 155 | 55 | 4 of 4 |

At 14 days the shared dates are 24 January to 5 February inclusive. Each belongs to the After Midnight follow-up and the Hong Kong baseline. At 28 days, 41 dates occur twice and 14 occur three times. That yields 55 shared dates and 69 entries beyond the first use of a date. These counts describe calendar reuse. They do not identify shared listeners or independent statistical observations. Never add the three nested horizons.

The switch calculation marks a change of the relevant opener within either period. The initial placement counts when its date is in range. An opener already featured throughout a period can have continuing exposure without an in-period switch. Both seven-day cases with no planned change start with the opener already featured. In the primary horizon the switch on 4 February counts for two campaigns, so four flags come from three different dates. A sensitivity subset requiring no switch would be empty if the schedule holds. The Malaysia follow-up contains the spring clock change. Its 14 dates cover 335 elapsed hours against 336 before.

## Optional replay with authorised aggregate data

Keep each later snapshot private. Use a separate copy of the header, with at most one row per case and horizon. Retain earlier dated extracts outside this publication. Point the command to a new output directory so that it cannot silently replace the design tables.

```sh
python3 -B replicate.py --observations snapshot.csv --out snapshot_results
```

No command extracts platform data or authenticates a user. Verify the source documents separately. The script can check the supplied dates and arithmetic, but it cannot authenticate analyst attestations. The three planned tables always describe the original schedule. The two outcome tables use only the separate snapshot. Record changes to the schedule and other publicity in the accompanying research record.

| Fields | Required meaning |
|---|---|
| `case`, `days` | Exact case name in the booking table and 7, 14 or 28 |
| `short_at`, `post_at` | Verified actual public timestamps with UTC offsets. Never copy booking dates as a substitute. |
| `captured_at`, `evidence_ref` | Offset-aware capture timestamp and a local, non-identifying evidence code. Preserve source report, filter, dated release evidence and full order checks privately. |
| `publication_verified`, `links_verified`, `comments_off` | Verify both releases, the intended full-song and playlist links, and each component’s comment state at publication. |
| `order_and_membership_stable` | Verify existence, membership and sequence for the exact playlist through both periods. A matching count alone is insufficient. |
| `scope_and_coverage_verified` | Confirm both effective date ranges with no gaps, the exact playlist, compatible definitions and the in-playlist watch-minute measure. Do not use public counters, upload totals, views or web-only ratios. |
| `before_start_pt`, `before_end_pt`, `after_start_pt`, `after_end_pt` | Effective report dates, formatted YYYY-MM-DD and checked against periods calculated from the actual post. |
| `minutes_before`, `minutes_after` | Non-negative, unrounded raw totals for minutes inside this playlist. Blank means inaccessible, incomplete, missing or suppressed. Enter zero only with affirmative evidence. |
| `opener_change` | Whether a placement or removal actually occurred from baseline start through follow-up end, including the excluded release date. Verify independently of the planned scenario. A same-day switch changes exposure across the periods even though release-day minutes are excluded. Code unknown as blank. The planned table counts in-period changes only. No booked case has a day-zero switch. |

Use `yes`, `no` or blank for the six verification and change fields. Missing values remain unknown. The conservative paired analysis requires all five verification fields to be affirmative and a Short preceding its post on the same Pacific date. A departure from the planned two-hour interval should be documented, even if the sequence remains on the same reporting date. Record a split release or unverified setting separately. The change field affects only the sensitivity subset. A blank on this field cannot qualify a case for that subset.

The script recomputes the periods from the observed post, checks calendar closure and rejects captures dated later than 18 June 2027 Singapore time. The analyst must also confirm inclusion by the final review. Coverage and valid source totals are necessary even after a date has closed. Only the first exclusion reason is returned. Malformed rows, unknown cases, duplicate keys and invalid minute values raise an error. Ineligible rows retain supplied raw totals but have no calculated change.

For an eligible case the signed daily difference is (minutes after − minutes before) divided by n. The summary weights cases equally and reports the median only with at least two usable primary pairs. Report each case individually, including the shorter three-track collection. The calculation covers the primary metric only. A descriptive difference cannot isolate a promotional effect or establish continuation to another track.

## Consistency rules

A release at or before the evidence cut-off of 1 January 2027 at 13:06:57 Singapore time makes a row ineligible. Raw totals are preserved. Timestamps for each release component must specify the same instant across horizons, even if their displayed offsets differ. For eligible rows captured at exactly the same instant, a longer nested period cannot have fewer minutes on either side. A contradiction in release instants or same-vintage nested totals raises an error before table output. Totals from different capture vintages may reflect revisions. Do not compare them without checking.

## Additional design tests

The file `schedule_stress.py` changes only the Hong Kong anchor for four clearly hypothetical scenarios and also shows the booked case. It leaves all real schedules untouched. No collection is promoted by running the code. With a seven-day shift, eight dates overlap the first collection and seven overlap Malaysia. With the original schedule, the common change has a weight of +1/14 per shared date for After Midnight and −1/14 for Hong Kong. The contrast sums to 13/7 for a common unit disturbance.

Each displayed horizon is its own comparison. Never sum the nested rows. Results reproduce design quantities only. The published files contain no estimated listening response.

© 2027 Albert Tan Sin Hon. All rights reserved. See the rights notice in the root directory.
