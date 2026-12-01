# Data provenance

Racecraft uses a bounded, non-commercial educational snapshot from [OpenF1](https://openf1.org/), an independent community API. Data was retrieved on 1 December 2026 UTC. The exact source queries, local window filters, row counts, and SHA-256 checksums are in [data/manifest.json](data/manifest.json).

| Case | Session | Drivers | Inclusive lap window | Records |
| --- | --- | --- | --- | --- |
| Zandvoort 2023 | 9149 | Pérez, Norris | 1–10 | See manifest |
| Silverstone 2024 | 9558 | Norris, Hamilton | 35–45 | See manifest |
| Singapore 2023 | 9165 | Russell, Norris | 43–59 | See manifest |

Each case has laps, stints, pit stops, weather samples, and race-control messages. Gaps are **calculated** as `(first lap start + first lap duration) − (second lap start + second lap duration)` for equal numbered laps. A positive value means the first named driver is estimated to have crossed later. These are not instantaneous gaps, live intervals, official finishing classifications, or cumulative partial-window sums. Lap-start timestamps and durations can have differing timing-line conventions around a pit stop; compare the complete pit cycle rather than a transient point. Every numerical finding displayed in a reconstruction is computed in Python.

Pit lane durations are not stationary service times or net race-time loss. Missing stationary times remain null. Weather station rainfall does not measure track-wide grip. In-laps, out-laps, deleted laps, traffic, and neutralisations are not silently removed from lap comparisons. Race-control messages use the leader's lap and can concern other drivers. Tyre stint endpoints remain the source values even when outside the bounded chart window.

## Terms and attribution

At verification, OpenF1's [FAQ](https://openf1.org/#faq) permits educational, personal learning, research, and non-commercial fan projects. Its footer states [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). Although its FAQ says credit is not required, Racecraft supplies attribution, original source links, and the licence in the app and repository. This snapshot and derived race-data tables are distributed under CC BY-NC-SA 4.0. Changes: selected drivers and windows, computed gaps/comparisons, renamed presentation fields. The application code is separately MIT licensed. No commercial-use rights are inferred. The app is not affiliated with Formula 1, FIA, or OpenF1.

No radio audio, broadcast footage, driver portraits, team logos, or official track artwork is bundled. The circuit illustrations are original abstract decorations, not measured circuit geometry.

## Reproduction

`python scripts/fetch_data.py` uses the manifest queries, throttles to no more than 25 requests/minute, and applies the recorded local filters. It writes to a separate directory by default. Compare against the existing hashes; upstream corrections may cause legitimate differences. Use `python scripts/prepare_data.py` only after deliberately replacing the raw inputs. Runtime requests never download races.

The snapshot contains 18 JSON files and 230 real source records. Individual missing or corrupt files produce explicit unavailable evidence. Values are never fabricated or filled from a language model.

## Independent case checks

- [McLaren Dutch GP report](https://www.mclaren.com/racing/formula-1/2023/dutch-grand-prix/2023-dutch-grand-prix/) corroborates Norris's first tyre change; [FIA Dutch GP report](https://api.fia.com/news/f1-max-verstappen-equals-consecutive-win-record-victory-rain-hit-dutch-grand-prix) corroborates Pérez stopping first as rain arrived.
- [FIA British GP report](https://www.fia.com/news/f1-hamilton-takes-emotional-record-breaking-ninth-win-silverstone-ahead-verstappen-and-norris) corroborates Hamilton's earlier switch and the pit-cycle reversal. Stationary wheel-change numbers in reports are not substituted into missing OpenF1 fields.
- [Mercedes Singapore GP report](https://www.mercedesamgf1.com/reports/race-report-2023-singapore-gp) corroborates the medium-tyre change during the virtual safety car. The case stops before the final-lap incident.

Reports are linked after submission because they contain spoilers. Source timings remain the numerical authority; narrative reports support only the historical sequence and the cautious interpretation. No report text is reproduced.
