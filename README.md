# From Discovery to Sustained Listening

**A longitudinal study of zero-budget, AI-assisted international music promotion**  
Albert Tan Sin Hon · Working paper and prospective research protocol · 1 January 2027 · v1.0.0

[Read the illustrated paper](https://github.com/Albertito-AI/bert-chan-sustained-listening/blob/main/From_Discovery_to_Sustained_Listening.pdf) · [Zenodo record](https://doi.org/10.5281/zenodo.25858914) · [Researcher ORCID](https://orcid.org/0009-0001-8996-7933)

**What would justify making another fifteen-second film?** A view on a Short, a play of the opening song and a minute inside a playlist answer different questions. This study follows four planned campaigns for Bert Chan. Its first findings concern the design of the marketing calendar. The initial record contains eight bookings and no completed comparisons of listening.

![Thirteen dates are counted positively for After Midnight and negatively for Hong Kong. Blue marks baseline, teal marks follow-up and orange marks an excluded launch.](Calendar_overlap.svg)

## The finding to take into a planning meeting

From 24 January to 5 February, the same thirteen dates enter the first collection’s follow-up and the next collection’s baseline. An unrelated increase of c minutes per date in each collection on just those dates contributes +13c/14 to one daily change and −13c/14 to the other. Their difference moves by 13c/7. This is a conditional calculation. No common shock or promotion effect has been estimated.

Shifting only Hong Kong by one week would lower the first overlap to eight dates and introduce seven with Malaysia. The portfolio would then have fifteen shared dates. The interactive exercise changes no real booking.

| Dates on each side | Campaign-date entries | Distinct dates | Shared dates | Cases with a planned feature change |
|---:|---:|---:|---:|---:|
| 7 | 56 | 55 | 1 | 2 of 4 |
| **14** | **112** | **99** | **13** | **4 of 4** |
| 28 | 224 | 155 | 55 | 4 of 4 |

## Study the case

1. Read **pages 3–10** for the marketing question, creative briefs and metric definitions.
2. Download [Campaign_Calendar.html](Campaign_Calendar.html) and open the saved file in a modern browser. It runs offline. Compare 7, 14 and 28 days, then try the Hong Kong example. The paper and CSV tables provide a non-interactive alternative.
3. Read **pages 11–17** to reconstruct the calendar, test the common-shock calculation and decide whether a pair qualifies.
4. Use **pages 18–23** to discuss the next creative decision, price the work, design a matched experiment and run the 45-minute seminar. The [decision worksheet](Field_notes.md) is a companion to that discussion.

## Reproduce the results

Use Python 3.11 or newer with the IANA time-zone database. No account, data connection or additional Python packages are needed. From the project root run

```sh
cd replication
python3 -B -m unittest -v
python3 -B replicate.py --out reproduced
python3 -B schedule_stress.py --out reproduced
```

Compare the seven generated tables with [the published tables](replication/tables). The [method and data dictionary](replication/README.md) explains the 23 tests, calendar rules, blank observation template and safeguards. All fixture outcomes are synthetic. No individual records, unpublished media links or live platform extracts are included. Keep all later account data outside this public repository.

## Availability and citation

The companion archive on Zenodo contains the explorer, analysis, tests, documentation and design tables. The paper is a separate PDF on the same record. The Zenodo snapshot is the archival edition. Citation files are provided in [CFF](CITATION.cff) and [BibTeX](CITATION.bib).

Tan, Albert Sin Hon (2027). *From Discovery to Sustained Listening: A Longitudinal Study of Zero-Budget, AI-Assisted International Music Promotion*. Working paper, version 1.0.0. Zenodo. https://doi.org/10.5281/zenodo.25858914

© 2027 Albert Tan Sin Hon. All rights reserved. [Rights and provenance](RIGHTS.md).
