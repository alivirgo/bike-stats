# Bike stats

My motorcycle riding in numbers, recorded by my phone's GPS with my own app, PotReport. I try to stay under 40 km/h.

**[Open the dashboard](https://alivirgo.github.io/bike-stats/)**: charts, a riding calendar and records, updated live from the app.

Data up to 2026-12-23.

## So far

|  |  |
|:---|---:|
| Distance ridden | 41.3 km |
| Riding time | 1 h 17 min |
| Average speed while moving | 32.0 km/h |
| Top speed | 52.2 km/h |
| Riding days | 5 |
| Rides | 9 |
| Riding days in a row with top speed ≤ 50 km/h | 1 (best 3) |
| Time at or under 40 km/h | 83.5% |
| Time at or under 45 km/h | 98.7% |
| Time at or under 50 km/h | 99.9% |

## By year

|  | Days | Distance | Riding time | Avg km/h | Top km/h | ≤ 40 | ≤ 45 | ≤ 50 |
|:---|---:|---:|---:|---:|---:|---:|---:|---:|
| 2026 | 5 | 41.3 km | 1 h 17 min | 32.0 | 52.2 | 83.5% | 98.7% | 99.9% |

## By month

|  | Days | Distance | Riding time | Avg km/h | Top km/h | ≤ 40 | ≤ 45 | ≤ 50 |
|:---|---:|---:|---:|---:|---:|---:|---:|---:|
| 2026-12 | 5 | 41.3 km | 1 h 17 min | 32.0 | 52.2 | 83.5% | 98.7% | 99.9% |

## Last 5 riding days

|  | Distance | Riding time | Avg km/h | Top km/h | ≤ 40 | ≤ 45 | ≤ 50 |
|:---|---:|---:|---:|---:|---:|---:|---:|
| 2026-12-23 | 7.3 km | 13 min | 34.0 | 47.1 | 73.2% | 97.4% | 100.0% |
| 2026-12-22 | 14.1 km | 26 min | 32.2 | 52.2 | 83.8% | 98.9% | 99.6% |
| 2026-12-21 | 13.4 km | 26 min | 31.5 | 48.1 | 86.2% | 99.2% | 100.0% |
| 2026-12-20 | 0.2 km | 0 min | 21.2 | 32.1 | 100.0% | 100.0% | 100.0% |
| 2026-12-18 | 6.4 km | 12 min | 31.1 | 47.7 | 87.3% | 98.8% | 100.0% |

Every day, month and year: [daily.csv](data/daily.csv), [monthly.csv](data/monthly.csv), [yearly.csv](data/yearly.csv), [stats.json](data/stats.json).

## How it is measured

- Speeds come from the phone's GPS (one reading a second), smoothed over 3 seconds so a single bad reading doesn't count.
- Riding time is time moving. Waiting at lights is not part of it, and walking after parking is not recorded.
- "≤ 40" is the share of riding time at 40 km/h or less: a speed shown as 41 or more counts as over.
- A riding day keeps the streak going when its top speed is 50 km/h or less. Days without riding don't break it.
- Only rides on the bike count. The app knows the rider's own kick-start and the sound of the engine; rides in a car or a rickshaw are left out.
- Only these numbers are published, and whether I'm on the bike right now: no places or routes.
