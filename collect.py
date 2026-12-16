"""Zeus price collector (runs on GitHub every hour, also when your PC is off).

Reads TSM's public price file for WoW Forever EU, realm "Normal", Alliance side, and keeps a history:
  fine.dat  - every item, one point per TSM update (about every few hours), last 14 days
              line: "<itemId> <hour>:<minBuyout>:<marketValue>:0 ..."
  daily.dat - every item, one point per day, last 90 days
              line: "<itemId> <day>:<minBuyout>:<marketValue>:<historical> ..."
  info.txt  - when TSM last updated the file, and counts
Prices are in copper. hour = unix time // 3600, day = unix time // 86400.
"""
import csv
import io
import os
import sys
import time
import urllib.request
from datetime import datetime, timezone

URL = "https://public-data.tradeskillmaster.com/forever/eu/realm/normal-alliance/items.csv"
FINE_DAYS, DAILY_DAYS = 14, 90


def load(path):
    data = {}
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            for line in f:
                parts = line.split()
                if len(parts) >= 2:
                    data[parts[0]] = parts[1:]
    return data


def save(path, data):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        for k in sorted(data, key=int):
            if data[k]:
                f.write(k + " " + " ".join(data[k]) + "\n")
    os.replace(tmp, path)


def put(series, key, point):
    """add a point; a point for the same hour/day replaces the last one"""
    if series and series[-1].split(":", 1)[0] == key:
        series[-1] = point
    else:
        series.append(point)


def to_int(v):
    try:
        return int(float(v))
    except (TypeError, ValueError):
        return 0


def main(state):
    os.makedirs(state, exist_ok=True)
    req = urllib.request.Request(URL, headers={"User-Agent": "zeus-preise (github actions)"})
    raw = urllib.request.urlopen(req, timeout=120).read().decode("utf-8")
    fine = load(os.path.join(state, "fine.dat"))
    daily = load(os.path.join(state, "daily.dat"))

    newest, n = 0, 0
    for row in csv.DictReader(io.StringIO(raw)):
        item = str(to_int(row.get("itemId")))
        mb, mv, hist = to_int(row.get("minBuyout")), to_int(row.get("marketValue")), to_int(row.get("historical"))
        if item == "0" or mb <= 0:
            continue
        try:
            t = int(datetime.strptime(row.get("updatedAt") or "", "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc).timestamp())
        except ValueError:
            t = int(time.time())
        newest = max(newest, t)
        hour, day = t // 3600, t // 86400
        put(fine.setdefault(item, []), str(hour), f"{hour}:{mb}:{mv}:0")
        put(daily.setdefault(item, []), str(day), f"{day}:{mb}:{mv}:{hist}")
        n += 1

    now = int(time.time())
    for item, s in fine.items():
        fine[item] = [p for p in s if int(p.split(":", 1)[0]) >= now // 3600 - FINE_DAYS * 24]
    for item, s in daily.items():
        daily[item] = [p for p in s if int(p.split(":", 1)[0]) >= now // 86400 - DAILY_DAYS]

    save(os.path.join(state, "fine.dat"), fine)
    save(os.path.join(state, "daily.dat"), daily)
    with open(os.path.join(state, "info.txt"), "w", encoding="utf-8") as f:
        f.write(f"at {newest}\nitems {n}\nrun {now}\n")
    print(f"{n} items, TSM time {datetime.fromtimestamp(newest, timezone.utc)} UTC")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "state")
