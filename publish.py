#!/usr/bin/env python3
"""Publish my public riding stats from the PotReport app to this repository.

PotReport writes Downloads/PotReport/bike-stats.json on the phone after every ride. This script takes
that file, keeps only the public numbers (anything it doesn't know is dropped), regenerates README.md
and data/*, then commits and pushes.

    python publish.py                  pull the file from the phone over adb (USB debugging on)
    python publish.py --file F.json    use a file instead, e.g. public-stats.json from "Export stats"
    python publish.py --dry-run        show the README it would write; change nothing
    python publish.py --no-push        update and commit, but don't push

Standard library only (Python 3.8+).
"""
import argparse
import csv
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
PHONE_DIR = "/sdcard/Download/PotReport"
DAILY_IN_README = 30

# ---------------------------------------------------------------- what may be published

DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
MONTH = re.compile(r"^\d{4}-\d{2}$")
YEAR = re.compile(r"^\d{4}$")

TOTALS = {
    "distance_km": "num", "riding_time_h": "num", "avg_kmh": "num", "top_kmh": "num",
    "riding_days": "int", "rides": "int",
    "pct_time_under_40": "num", "pct_time_under_45": "num", "pct_time_under_50": "num",
    "streak_under_50_days": "int", "best_streak_under_50_days": "int",
}
PERIOD = {
    "riding_days": "int", "distance_km": "num", "riding_time_min": "num", "avg_kmh": "num", "top_kmh": "num",
    "rides": "int", "pct_under_40": "num", "pct_under_45": "num", "pct_under_50": "num",
}
DAY = {k: v for k, v in PERIOD.items() if k != "riding_days"}
DAY["top_under_50"] = "bool"


def _value(v, kind):
    if v is None:
        return None
    if kind == "bool":
        return v if isinstance(v, bool) else None
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        return None
    if kind == "int":
        return int(v)
    return float(v)


def _pick(src, spec):
    return {k: _value(src.get(k), kind) for k, kind in spec.items()}


def sanitize(raw):
    """Rebuilds the stats from the known public fields only."""
    if not isinstance(raw, dict) or raw.get("schema") != 1:
        raise SystemExit("Not a PotReport bike-stats file (schema 1).")
    gen = str(raw.get("generated", ""))
    if not DATE.match(gen):
        raise SystemExit("The file has no valid 'generated' date.")
    out = {"schema": 1, "generated": gen, "totals": _pick(raw.get("totals") or {}, TOTALS)}
    out["daily"] = [dict(date=d["date"], **_pick(d, DAY)) for d in raw.get("daily") or [] if DATE.match(str(d.get("date", "")))]
    out["monthly"] = [dict(month=m["month"], **_pick(m, PERIOD)) for m in raw.get("monthly") or [] if MONTH.match(str(m.get("month", "")))]
    out["yearly"] = [dict(year=y["year"], **_pick(y, PERIOD)) for y in raw.get("yearly") or [] if YEAR.match(str(y.get("year", "")))]
    return out


# ---------------------------------------------------------------- getting the file

def find_adb():
    for c in (shutil.which("adb"),
              os.path.join(os.environ.get("ANDROID_HOME", ""), "platform-tools", "adb.exe"),
              os.path.join(os.environ.get("LOCALAPPDATA", ""), "Android", "Sdk", "platform-tools", "adb.exe")):
        if c and os.path.isfile(c):
            return c
    raise SystemExit("adb not found. Install Android platform-tools or use --file.")


def pull_from_phone(serial):
    adb = [find_adb()] + (["-s", serial] if serial else [])
    devices = [l.split("\t")[0] for l in subprocess.run([adb[0], "devices"], capture_output=True, text=True).stdout.splitlines()[1:]
               if l.endswith("\tdevice")]
    if not devices:
        raise SystemExit("No phone found. Connect it with USB debugging on (and allow this computer), or use --file.")
    if len(devices) > 1 and not serial:
        raise SystemExit("More than one device: choose one with --serial (" + ", ".join(devices) + ").")
    # After a reinstall Android names new copies "bike-stats (1).json": take the newest.
    listing = subprocess.run(
        adb + ["shell", f'for f in {PHONE_DIR}/bike-stats*.json; do [ -f "$f" ] && echo "$(stat -c %Y "$f") $f"; done'],
        capture_output=True, text=True).stdout
    files = sorted((int(t), p) for t, p in (l.split(" ", 1) for l in listing.splitlines() if " " in l and l.split(" ", 1)[0].isdigit()))
    if not files:
        raise SystemExit(f"No bike-stats.json in {PHONE_DIR} yet. It is written after a ride with PotReport 1.3 or later.")
    path = files[-1][1]
    tmp = Path(tempfile.mkdtemp()) / "bike-stats.json"
    r = subprocess.run(adb + ["pull", path, str(tmp)], capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit("adb pull failed: " + r.stderr.strip())
    print(f"Pulled {path}")
    return tmp


# ---------------------------------------------------------------- writing

def f1(v, unit=""):
    return "–" if v is None else f"{v:,.1f}{unit}"


def pct(v):
    return "–" if v is None else f"{v:.1f}%"


def hours(h):
    if h is None:
        return "–"
    m = round(h * 60)
    return f"{m // 60} h {m % 60:02d} min" if m >= 60 else f"{m} min"


def minutes(m):
    return "–" if m is None else hours(m / 60)


def table(header, rows):
    out = ["| " + " | ".join(header) + " |", "|" + "|".join("---:" if i else ":---" for i in range(len(header))) + "|"]
    out += ["| " + " | ".join(r) + " |" for r in rows]
    return "\n".join(out)


def period_row(label, p):
    return [label, str(p["riding_days"]), f1(p["distance_km"], " km"), minutes(p["riding_time_min"]), f1(p["avg_kmh"]),
            f1(p["top_kmh"]), pct(p["pct_under_40"]), pct(p["pct_under_45"]), pct(p["pct_under_50"])]


PERIOD_HEADER = ["", "Days", "Distance", "Riding time", "Avg km/h", "Top km/h", "≤ 40", "≤ 45", "≤ 50"]


def readme(s):
    t = s["totals"]
    lines = [
        "# Bike stats",
        "",
        "My motorcycle riding in numbers, recorded by my phone's GPS with my own app, PotReport. "
        "I try to stay under 40 km/h.",
        "",
        f"Updated {s['generated']}.",
        "",
    ]
    if not t.get("riding_days"):
        lines += ["No rides published yet.", ""]
    else:
        streak, best = t["streak_under_50_days"], t["best_streak_under_50_days"]
        lines += [
            "## So far",
            "",
            table(["", ""], [
                ["Distance ridden", f1(t["distance_km"], " km")],
                ["Riding time", hours(t["riding_time_h"])],
                ["Average speed while moving", f1(t["avg_kmh"], " km/h")],
                ["Top speed", f1(t["top_kmh"], " km/h")],
                ["Riding days", str(t["riding_days"])],
                ["Rides", str(t["rides"])],
                ["Riding days in a row with top speed ≤ 50 km/h", f"{streak} (best {best})"],
                ["Time at or under 40 km/h", pct(t["pct_time_under_40"])],
                ["Time at or under 45 km/h", pct(t["pct_time_under_45"])],
                ["Time at or under 50 km/h", pct(t["pct_time_under_50"])],
            ]),
            "",
            "## By year",
            "",
            table(PERIOD_HEADER, [period_row(y["year"], y) for y in reversed(s["yearly"])]),
            "",
            "## By month",
            "",
            table(PERIOD_HEADER, [period_row(m["month"], m) for m in reversed(s["monthly"])]),
            "",
            "## Last riding day" if len(s["daily"]) == 1 else f"## Last {min(DAILY_IN_README, len(s['daily']))} riding days",
            "",
            table(["", "Distance", "Riding time", "Avg km/h", "Top km/h", "≤ 40", "≤ 45", "≤ 50"],
                  [[d["date"], f1(d["distance_km"], " km"), minutes(d["riding_time_min"]), f1(d["avg_kmh"]), f1(d["top_kmh"]),
                    pct(d["pct_under_40"]), pct(d["pct_under_45"]), pct(d["pct_under_50"])]
                   for d in list(reversed(s["daily"]))[:DAILY_IN_README]]),
            "",
            "Every day, month and year: [daily.csv](data/daily.csv), [monthly.csv](data/monthly.csv), "
            "[yearly.csv](data/yearly.csv), [stats.json](data/stats.json).",
            "",
        ]
    lines += [
        "## How it is measured",
        "",
        "- Speeds come from the phone's GPS (one reading a second), smoothed over 3 seconds so a single bad reading "
        "doesn't count.",
        "- Riding time is time moving. Waiting at lights is not part of it, and walking after parking is not recorded.",
        "- \"≤ 40\" is the share of riding time at 40 km/h or less: a speed shown as 41 or more counts as over.",
        "- A riding day keeps the streak going when its top speed is 50 km/h or less. Days without riding "
        "don't break it.",
        "- Only these numbers are published: no places, routes or times of day.",
        "",
    ]
    return "\n".join(lines)


def write_csv(path, rows, fields):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(fields)
        for r in rows:
            w.writerow(["" if r[k] is None else (("yes" if r[k] else "no") if isinstance(r[k], bool) else r[k]) for k in fields])


def write_all(s, root):
    data = root / "data"
    data.mkdir(parents=True, exist_ok=True)
    (data / "stats.json").write_text(json.dumps(s, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    write_csv(data / "daily.csv", s["daily"], ["date"] + list(DAY))
    write_csv(data / "monthly.csv", s["monthly"], ["month"] + list(PERIOD))
    write_csv(data / "yearly.csv", s["yearly"], ["year"] + list(PERIOD))
    (root / "README.md").write_text(readme(s), encoding="utf-8")


def git(*args, check=True):
    r = subprocess.run(["git", "-C", str(ROOT)] + list(args), capture_output=True, text=True)
    if check and r.returncode != 0:
        raise SystemExit(f"git {' '.join(args)} failed: {r.stderr.strip()}")
    return r


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--file", help="use this bike-stats.json instead of pulling it from the phone")
    ap.add_argument("--serial", help="adb serial of the phone, if more than one device is connected")
    ap.add_argument("--dry-run", action="store_true", help="print the README it would write and change nothing")
    ap.add_argument("--no-push", action="store_true", help="commit but don't push")
    a = ap.parse_args()

    src = Path(a.file) if a.file else pull_from_phone(a.serial)
    s = sanitize(json.loads(src.read_text(encoding="utf-8")))

    if a.dry_run:
        tmp = Path(tempfile.mkdtemp())
        write_all(s, tmp)
        sys.stdout.reconfigure(encoding="utf-8")
        print((tmp / "README.md").read_text(encoding="utf-8"))
        return

    write_all(s, ROOT)
    git("add", "README.md", "data")
    if git("diff", "--cached", "--quiet", check=False).returncode == 0:
        print("No change since the last publish.")
        return
    git("commit", "-m", f"Stats up to {s['generated']}")
    print(f"Committed stats up to {s['generated']}.")
    if not a.no_push:
        git("push")
        print("Pushed.")


if __name__ == "__main__":
    main()
