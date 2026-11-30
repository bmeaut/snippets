# Review of report.md against data/production_2026.csv

All figures were recomputed from the CSV (18 rows: 6 months × 3 lines).

Reference totals: units 60,328; scrap 2,015 (3.34 %); downtime 375.5 h; energy 122,558 kWh.

| Line | Units | Scrap | Scrap % | Downtime (h) | kWh/unit |
|---|---|---|---|---|---|
| A | 26,363 | 803 | 3.05 | 107.9 | 2.062 |
| B | 18,451 | 811 | 4.40 | 196.2 | 2.019 |
| C | 15,514 | 401 | 2.58 | 71.4 | 1.994 |

| Month | Units | Scrap % | Downtime (h) |
|---|---|---|---|
| May | 10,074 | 3.50 | 58.6 |
| Jun | 9,875 | 3.15 | 56.2 |
| Jul | 10,116 | 3.27 | 52.7 |
| Aug | 9,441 | 3.12 | 98.8 |
| Sep | 10,223 | 3.33 | 58.8 |
| Oct | 10,599 | 3.63 | 50.4 |

## Claim-by-claim

| # | Claim | Verdict | Correct value / evidence | Reason |
|---|---|---|---|---|
| 1 | Total production was 60,328 units | OK | 60,328 | Sum matches. |
| 2 | Overall scrap rate 3.3 % | OK | 2,015 / 60,328 = 3.34 % | Rounds to 3.3 %. |
| 3 | Output grew 12 % from May to October | WRONG | 10,074 → 10,599 = **+5.2 %** | The growth is about 5 %, not 12 %. |
| 4 | October was the highest-output month, with 10,599 units | OK | Oct 10,599 vs Sep 10,223 (next highest) | Correct. |
| 5 | Scrap rates improved steadily on all three lines | WRONG | Plant scrap % went 3.50 → 3.15 → 3.27 → 3.12 → 3.33 → 3.63, so October is the worst month. Line A: 3.43 → 2.82, but it is non-monotonic. Line B: 4.62 → 4.28, flat and noisy. Line C: 2.26 → **4.17**, which is worse. | There is no steady improvement, and Line C deteriorated sharply. |
| 6 | This shows the spring quality measures are working | NOT SUPPORTED | The data has no information on quality measures. The premise (claim 5) is also false. | The causal claim has no basis. |
| 7 | Line A produced 26,363 units, the most of any line | OK | A 26,363; B 18,451; C 15,514 | Correct. |
| 8 | Line B's August output dropped to 2,288 units | OK | Aug B = 2,288 (other months 3,033–3,432) | Correct. |
| 9 | Line B's August downtime rose to 67.6 h | OK | Aug B = 67.6 h (other months 21.7–29.6) | Correct. |
| 10 | The August drop was caused by a supplier delay | NOT SUPPORTED | The CSV has no cause field. | The cause is not in the data. Cite a source or remove it. |
| 11 | Overall downtime peaked in September | WRONG | Aug 98.8 h; Sep 58.8 h | The peak was in **August**. |
| 12 | Line B had the highest scrap rate, at 4.4 % | OK | 811 / 18,451 = 4.40 % | Correct. |
| 13 | Line B's 811 scrap of 18,451 produced | OK | 811 and 18,451 | Both figures are correct. |
| 14 | These correspond to a scrap rate of 3.4 % | WRONG | 4.40 % | This contradicts claim 12 and the figures it cites. |
| 15 | This is "slightly above the plant average" | WRONG | 4.40 % vs 3.34 % plant average, about 1.3× (+1.06 pts) | It is clearly above average. Line B has the worst rate in every month. |
| 16 | Line C's October scrap rate nearly tripled vs September | WRONG | Sep 2.52 % → Oct 4.17 % = **×1.65** (scrap units 65 → 111 = ×1.7) | It rose by about two thirds. Investigating is still warranted, since October is Line C's worst month. |
| 17 | Line C had the lowest total downtime, 71.4 h | OK | C 71.4; A 107.9; B 196.2 | Correct. |
| 18 | Energy per unit was close to 2.0 kWh on all lines | OK | A 2.06, B 2.02, C 1.99 | Correct. |
| 19 | Line C had the highest energy use per unit | WRONG | Highest is **Line A (2.062)**. Line C is the **lowest** (1.994). | The ranking is reversed. |
| 20 | Line C is therefore the first energy-audit candidate | WRONG | It rests on claim 19. If any line is audited, it would be Line A. The differences are only about 3 %. | The conclusion is based on a false premise. |
| 21 | Total energy consumption was 122.6 GWh | WRONG | 122,558 kWh = **0.1226 GWh** (122.6 MWh) | The unit is off by a factor of 1,000. |
| 22 | Scrap is improving everywhere | WRONG | See claim 5. | Scrap is not improving everywhere. |
| 23 | Output is growing strongly | WRONG | +5.2 % May to Oct, with dips in June and August | The growth is modest. |
| 24 | No further quality actions are needed | NOT SUPPORTED | Line B is at 4.4 %. Line C's October spike is 4.17 %. Plant scrap is at its highest in October (3.63 %). | It follows from false premises and contradicts the report's own advice to investigate Line C. |
| 25 | The next quarter should focus on a Line C energy audit | NOT SUPPORTED | See claims 19–20. | The recommendation is based on a false premise. |

## Problems that must be fixed before sending

1. **Output growth:** change "12 %" to about **5 %** (10,074 → 10,599).
2. **Scrap trend:** remove "improved steadily on all three lines" and the claim that quality measures are working. Scrap is not improving, October is the worst month at 3.63 %, and Line C worsened sharply.
3. **Line B scrap rate:** the text says 4.4 % and 3.4 % for the same line. The correct figure is **4.4 %**, and it is well above the 3.3 % plant average, not "slightly above".
4. **Line C October scrap:** "nearly tripled" is wrong. It rose from 2.5 % to 4.2 % (about ×1.65).
5. **Downtime peak:** it was in **August** (98.8 h), not September.
6. **Supplier delay:** remove it or support it with an external source. The data does not show it.
7. **Energy per unit:** Line C has the **lowest** energy use per unit (1.99 kWh), and Line A has the highest (2.06 kWh). Drop or redo the Line C audit recommendation.
8. **Total energy:** 122,558 kWh is **0.12 GWh** (122.6 MWh), not 122.6 GWh.
9. **Recommendation section:** rewrite it. Quality actions are needed for Line B (persistently high scrap) and Line C (October spike). The energy audit has no data-driven priority, because the differences between lines are small.
