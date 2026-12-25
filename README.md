# Bike stats

My motorcycle riding in numbers, recorded by my phone's GPS with my own app, PotReport. I try to stay under 50 km/h.

**[Open the dashboard](https://alivirgo.github.io/bike-stats/)**: charts, a riding calendar and records, updated live from the app.

Data up to 2026-12-25.

## So far

|  |  |
|:---|---:|
| Distance ridden | 67.2 km |
| Riding time | 2 h 17 min |
| Average speed while moving | 29.5 km/h |
| Top speed | 52.2 km/h |
| Riding days | 7 |
| Rides | 20 |
| Riding days in a row under 50 km/h | 3 (best 3) |
| Days over 50 km/h | 1 of 7 |
| Riding time 0 to 40 km/h | 88.0% |
| Riding time 41 to 50 km/h | 11.9% |
| Riding time over 50 km/h | 0.1% |

## By year

|  | Days | Distance | Riding time | Avg km/h | Top km/h | 0 to 40 | 41 to 50 | Over 50 |
|:---|---:|---:|---:|---:|---:|---:|---:|---:|
| 2026 | 7 | 67.2 km | 2 h 17 min | 29.5 | 52.2 | 88.0% | 11.9% | 0.1% |

## By month

|  | Days | Distance | Riding time | Avg km/h | Top km/h | 0 to 40 | 41 to 50 | Over 50 |
|:---|---:|---:|---:|---:|---:|---:|---:|---:|
| 2026-12 | 7 | 67.2 km | 2 h 17 min | 29.5 | 52.2 | 88.0% | 11.9% | 0.1% |

## Last 7 riding days

|  | Distance | Riding time | Avg km/h | Top km/h | 0 to 40 | 41 to 50 | Over 50 |
|:---|---:|---:|---:|---:|---:|---:|---:|
| 2026-12-25 | 0.7 km | 1 min | 30.5 | 40.1 | 100.0% | 0.0% | 0.0% |
| 2026-12-24 | 14.0 km | 29 min | 28.8 | 48.7 | 91.9% | 8.1% | 0.0% |
| 2026-12-23 | 17.2 km | 39 min | 26.6 | 47.1 | 87.7% | 12.3% | 0.0% |
| 2026-12-22 | 14.1 km | 26 min | 32.2 | 52.2 | 83.8% | 15.8% | 0.4% |
| 2026-12-21 | 14.7 km | 29 min | 30.8 | 48.1 | 87.7% | 12.3% | 0.0% |
| 2026-12-20 | 0.2 km | 0 min | 21.2 | 32.1 | 100.0% | 0.0% | 0.0% |
| 2026-12-18 | 6.4 km | 12 min | 31.1 | 47.7 | 87.3% | 12.7% | 0.0% |

Every day, month and year: [daily.csv](data/daily.csv), [monthly.csv](data/monthly.csv), [yearly.csv](data/yearly.csv), [stats.json](data/stats.json).

## How it is measured

- Speeds come from the phone's GPS (one reading a second), smoothed over 3 seconds so a single bad reading doesn't count.
- Riding time is time moving. Waiting at lights is not part of it, and walking after parking is not recorded.
- The three speed columns are shares of the riding time and add up to 100%. A speed shown as 51 or more is over 50.
- A riding day keeps the streak going when its top speed is 50 km/h or less. Days without riding don't break it.
- The limit is the one set in the app. When it changes, every day is counted again with the new one.
- Only rides on the bike count. The app knows it by how it shakes the phone, its engine and its kick-start; rides in a car are left out.
- Only these numbers are published, and whether I'm on the bike right now: no places or routes.
