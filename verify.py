"""Recheck a pair of historical public rating records. Python 3.9+, no API key."""
import argparse
import json
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from urllib.parse import urlencode
from urllib.request import Request, urlopen

API = "https://api.battle.training/api/"
PAIR = (("qk-waypoint-weaver", "v1", "m_3710f8c74149"),
        ("house-starter", "starter-3", "m_d85cf82908a4"))


def read(path):
    req = Request(API + path, headers={"User-Agent": "WaypointRatings/1.0"})
    with urlopen(req, timeout=16) as response:
        return json.load(response)


def extract(match, name, version):
    if (match.get("status") != "done" or match.get("ladder") != "public"
            or match.get("set_size") != 2):
        return None
    for side in ("a", "b"):
        row = match[side]
        if (row["bot"], row["version"]) == (name, version):
            return (match["finished_at"], match["id"],
                    row["rating_before"], row["rating_after"])
    return None


def compare(left, right):
    gap = abs(left[0] - right[0])
    if gap >= 1000:
        raise ValueError("Historical observations are not within one second")
    return gap, left[3] - right[3]


def ordered(rows):
    records = {}
    for row in rows:
        if row is None:
            continue
        if records.setdefault(row[1], row) != row:
            raise ValueError("Inconsistent copies of " + row[1])
    return sorted(records.values())


def history(name, version, target, rounds=12):
    query = dict(bot=name, limit=200)
    rows, seen = [], set()
    for _ in range(rounds):
        page = read("matches?" + urlencode(query))
        raw = page["matches"]
        rows.extend(extract(item, name, version) for item in raw)
        found = ordered(rows)
        # The count is deliberately a lower bound if the archive is truncated.
        ids = [r[1] for r in found]
        if target in ids and ids.index(target) >= 100 and len(ids) > ids.index(target) + 1:
            break
        cursor = page.get("next_before")
        if not cursor or cursor in seen:
            break
        seen.add(cursor)
        query["before"] = cursor
    if target not in ids:
        raise ValueError("Target absent from the available history")
    index = ids.index(target)
    if index < 99 or index + 1 >= len(found):
        raise ValueError("Insufficient history for the threshold and next set")
    return index + 1, found[index], found[index + 1]


def inspect(spec, full):
    name, version, target = spec
    observation = extract(read("matches/" + target), name, version)
    if not observation or observation[1] != target:
        raise ValueError("Unexpected public match")
    report = {"bot": name, "target": target, "UTC": datetime.fromtimestamp(
        observation[0] / 1000, timezone.utc).isoformat(), "rating_before": observation[2],
        "rating_after": observation[3]}
    if full:
        count, historical, following = history(name, version, target)
        if historical != observation:
            raise ValueError("List and detail endpoints disagree")
        report.update(min_sets_through_target=count, next_id=following[1],
                      next_before=following[2], continuous=following[2] == observation[3])
        if not report['continuous']:
            raise ValueError("Next recorded rating changed outside the selected set")
    live = read("bots/" + name)["versions"]
    current = next((x for x in live if x["active"]), None)
    report["active_version_now"] = None if not current else {
        k: current[k] for k in ("label", "rating", "score", "games")}
    return observation, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--full", action="store_true", help="also count prior sets, checking next-set continuity")
    args = parser.parse_args()
    with ThreadPoolExecutor(max_workers=2) as pool:
        (x, a), (y, b) = pool.map(lambda p: inspect(p, args.full), PAIR)
    delta, spread = compare(x, y)
    print(json.dumps({"observations": [a, b], "time_gap_ms": delta,
                      "historical_rating_difference": spread}, indent=2))


if __name__ == "__main__":
    main()
