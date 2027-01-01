"""Dependency-free search, cue planning and integrity checks. Python 3.10+."""
import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))

def safe(path):
    target = (ROOT / path).resolve()
    if not target.is_relative_to(ROOT):
        raise ValueError("Path outside the library")
    return target

def plan(rows, spec):
    by_id = {r["id"]: r for r in rows}
    events = []
    for cue in spec["cues"]:
        r = by_id[cue["id"]]
        speed = float(cue.get("speed", 1))
        event = float(cue["event_seconds"])
        if speed <= 0 or event < 0:
            raise ValueError("speed must be positive; event must be nonnegative")
        anchor = cue.get("align", "sync")
        if anchor not in ("sync", "end"):
            raise ValueError("align must be sync or end")
        offset = r["duration_ms" if anchor == "end" else "sync_ms"] / 1000 / speed
        raw = event - offset
        gain = float(cue.get("gain_db", -6))
        if not -80 <= gain <= 12:
            raise ValueError("gain_db outside -80..12")
        events.append(dict(id=r["id"], path=r["path"], source=r["source"],
            event_seconds=event, start_seconds=max(0, raw),
            trim_source_seconds=max(0, -raw * speed),
            speed=speed, gain_db=gain, align=anchor,
            reason=cue.get("reason", "")))
    return dict(version="1.1.0", cues=events)

def verify():
    rows = read(ROOT / "catalog.json")
    ids = [r["id"] for r in rows]
    assert len(ids) == len(set(ids)), "Duplicate IDs"
    assert len(rows) == len(list((ROOT / "audio").glob("*/*.wav"))), "Audio count mismatch"
    for row in rows:
        assert safe(row["path"]).is_file(), row["path"]
        assert 0 <= row["sync_ms"] <= row["duration_ms"]
    for line in (ROOT / "SHA256.txt").read_text().splitlines():
        digest, path = line.split("  ", 1)
        assert hashlib.sha256(safe(path).read_bytes()).hexdigest() == digest, path
    print(f"PASS: {len(rows)} assets; unique IDs, paths, sync points and SHA256.")

def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("search")
    s.add_argument("query", nargs="?", default="")
    s.add_argument("--category", default="")
    s.add_argument("--picks", action="store_true")
    s.add_argument("--limit", type=int, default=12)
    s.add_argument("--max-ms", type=float, default=float("inf"))
    sub.add_parser("verify")
    s = sub.add_parser("plan")
    s.add_argument("cues")
    s.add_argument("--out", required=True)
    a = p.parse_args()
    if a.cmd == "verify":
        return verify()
    rows = read(ROOT / "catalog.json")
    if a.cmd == "plan":
        # Exclusive write: never silently replace an existing cue plan.
        with Path(a.out).open("x", encoding="utf-8") as f:
            json.dump(plan(rows, read(a.cues)), f, indent=2, ensure_ascii=False)
        print(a.out)
        return
    tokens = a.query.casefold().split()
    result = [r for r in rows if all(t in (r["id"]+" "+r["tags"]+" "+r["category"]).casefold()
              for t in tokens) and r["category"].startswith(a.category)
              and (not a.picks or r.get("pick")) and r["duration_ms"] <= a.max_ms]
    print(json.dumps(result[:max(0, a.limit)], indent=2, ensure_ascii=False))

if __name__ == "__main__":
    main()
