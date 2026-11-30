# Review of `report.md` (Production Report May – October 2026)

All figures were recomputed from `data/production_2026.csv` (18 rows: 3 lines × 6 months, 2026-05 to 2026-10).
Scrap rate = scrap_units / units_produced. Energy per unit = energy_kwh / units_produced.

## Reference figures

| | Units | Scrap | Scrap rate | Downtime (h) | Energy (kWh) | kWh/unit |
|---|---:|---:|---:|---:|---:|---:|
| Line A | 26,363 | 803 | 3.05 % | 107.9 | 54,369 | 2.06 |
| Line B | 18,451 | 811 | 4.40 % | 196.2 | 37,250 | 2.02 |
| Line C | 15,514 | 401 | 2.58 % | 71.4 | 30,939 | 1.99 |
| **Total** | **60,328** | **2,015** | **3.34 %** | **375.5** | **122,558** | 2.03 |

| Month | Units | Scrap rate | Downtime (h) |
|---|---:|---:|---:|
| May | 10,074 | 3.50 % | 58.6 |
| Jun | 9,875 | 3.15 % | 56.2 |
| Jul | 10,116 | 3.27 % | 52.7 |
| Aug | 9,441 | 3.12 % | **98.8** |
| Sep | 10,223 | 3.33 % | 58.8 |
| Oct | **10,599** | 3.63 % | 50.4 |

Scrap rate by line and month (%):

| Line | May | Jun | Jul | Aug | Sep | Oct |
|---|---:|---:|---:|---:|---:|---:|
| A | 3.43 | 2.73 | 2.86 | 3.02 | 3.42 | 2.82 |
| B | 4.62 | 4.35 | 4.62 | 4.76 | 3.84 | 4.28 |
| C | 2.26 | 2.42 | 2.22 | 1.87 | 2.52 | 4.17 |

## Claim-by-claim review

| # | Claim | Verdict | Correct value / evidence | Reason |
|---|---|---|---|---|
| 1 | Total output May–Oct: 60,328 units | OK | 60,328 | Sum of `units_produced` matches. |
| 2 | Overall scrap rate 3.3 % | OK | 2,015 / 60,328 = 3.34 % | Matches after rounding. |
| 3 | Total output grew 12 % from May to October | **WRONG** | 10,074 → 10,599 = **+5.2 %** | Growth is less than half the stated figure. |
| 4 | October was the highest-output month, 10,599 units | OK | Oct = 10,599 (next: Sep 10,223) | Matches. |
| 5 | Scrap rates improved steadily on all three lines | **WRONG** | A: 3.43→2.82 but fluctuating (3.42 in Sep); B: 4.62→4.28, not steady (4.76 in Aug); C: 2.26→**4.17** (worsened). Plant rate Oct 3.63 % is the highest of all months | No line improved steadily; Line C deteriorated sharply. |
| 6 | This shows the quality measures introduced in spring are working | **NOT SUPPORTED** | Dataset contains no information on quality measures; scrap trend does not show improvement | Causal claim with no data, built on claim 5, which is false. |
| 7 | Line A was the main workhorse, 26,363 units, most of any line | OK | A 26,363; B 18,451; C 15,514 | Matches. |
| 8 | Line B August output dropped to 2,288 units | OK | Aug Line B = 2,288 (other months 3,033–3,432) | Matches. |
| 9 | Line B August downtime rose to 67.6 hours | OK | 67.6 h (other months 21.7–29.6 h) | Matches. |
| 10 | The August drop on Line B was caused by a delay from our main supplier | **NOT SUPPORTED** | Dataset has no cause/supplier field | Cause cannot be verified from the data; needs a source or must be removed. |
| 11 | Overall, downtime peaked in September | **WRONG** | Peak is **August, 98.8 h**; September 58.8 h | Wrong month. |
| 12 | Line B had the highest scrap rate of the three lines, at 4.4 % | OK | B 4.40 % vs A 3.05 %, C 2.58 % | Matches. |
| 13 | Line B: 811 scrap units out of 18,451 produced | OK | 811 / 18,451 | Both numbers match. |
| 14 | …correspond to a scrap rate of 3.4 % | **WRONG** | 811 / 18,451 = **4.40 %** | Arithmetic error; also contradicts the previous sentence (4.4 %). |
| 15 | …slightly above the plant average | **WRONG** | 4.40 % vs 3.34 % average: +1.06 pp, i.e. ~32 % higher | Not "slightly" above; Line B is well above average. |
| 16 | Line C's scrap rate in October nearly tripled compared with September | **WRONG** | Sep 2.52 % → Oct 4.17 % = **×1.65** (+65 %); scrap units 65 → 111 (×1.7) | A large increase that does need investigating, but it did not "nearly triple". |
| 17 | Line C had the lowest total downtime, 71.4 hours | OK | C 71.4 h; A 107.9 h; B 196.2 h | Matches. |
| 18 | Energy per unit close to 2.0 kWh on all lines | OK | A 2.06, B 2.02, C 1.99 kWh/unit | All within ~3 % of 2.0. |
| 19 | Line C had the highest energy use per unit | **WRONG** | Line C has the **lowest** (1.99); Line A is highest (2.06) | Ranking is reversed. |
| 20 | Line C is the first candidate for an energy audit | **WRONG** (follows from 19) | Line A has the highest kWh/unit and the highest total energy (54,369 kWh) | Based on a false premise; Line A would be the logical candidate. |
| 21 | Total energy consumption was 122.6 GWh | **WRONG** | 122,558 kWh = **122.6 MWh** (0.12 GWh) | Unit error, overstates the figure by a factor of 1,000. |
| 22 | Scrap is improving everywhere | **WRONG** | See claim 5; Oct plant scrap rate 3.63 % is the period high; Line C +65 % in October | Repeats the false claim. |
| 23 | Output is growing strongly | **WRONG / overstated** | +5.2 % May→Oct; output dipped in Jun and Aug | Modest, uneven growth, not "strong". |
| 24 | No further quality actions are needed | **NOT SUPPORTED** (contradicted) | Line B at 4.4 % scrap throughout; Line C scrap jumped in October | The report itself flags Line C for investigation. Conclusion conflicts with the data. |
| 25 | Focus next quarter should be the energy audit on Line C | **NOT SUPPORTED** | Line C is the *most* energy-efficient line | Recommendation rests on claim 19, which is false. |

**Totals:** 10 OK, 11 WRONG, 4 NOT SUPPORTED (25 claims; 20 and 23 counted as WRONG).

## Must fix before sending

1. **Output growth**: 12 % → **5.2 %** (May 10,074 → Oct 10,599); drop "growing strongly".
2. **Scrap trend**: remove "improved steadily on all three lines" and "scrap is improving everywhere". Line C worsened sharply in October and the plant-wide rate in October (3.63 %) is the highest of the period. Remove the claim that the spring quality measures are working.
3. **Downtime peak**: September → **August (98.8 h)**.
4. **Line B scrap rate**: delete the "3.4 %" (correct is 4.4 %) and replace "slightly above the plant average" (it is ~1.1 pp / ~32 % above the 3.3 % average).
5. **Line C October scrap**: "nearly tripled" → rose by about **65 %** (2.5 % → 4.2 %). Keep the recommendation to investigate.
6. **Energy per unit**: Line C has the **lowest** energy per unit, not the highest; Line A has the highest (2.06 kWh). Redirect or rethink the energy audit recommendation.
7. **Total energy unit**: 122.6 GWh → **122.6 MWh** (122,558 kWh).
8. **Supplier delay cause for Line B in August**: cite a source or remove; it is not in the data.
9. **Recommendation section**: rewrite. "No further quality actions are needed" is contradicted by Line B's persistently high scrap and Line C's October jump.
