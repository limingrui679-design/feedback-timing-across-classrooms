from pathlib import Path
import hashlib, shutil, json, csv, itertools, statistics as st, math

here = Path(__file__).resolve().parent
dest = here / "public"
dest.mkdir(exist_ok=True)
teach = here / ".inputs" / "business-reasoning-studio"
feedback = here / ".inputs" / "feedback-timing-across-classrooms"


def read(p):
    return list(csv.DictReader(p.open()))


def load(p):
    return json.loads(p.read_text())


def save(s, d):
    (dest / s).write_text(json.dumps(d, ensure_ascii=False, separators=(",", ":")))


for r, out in [(teach, "reasoning-license.txt"), (feedback, "feedback-license.txt")]:
    shutil.copy(r / "LICENSE", dest / out)
for name in ["cases.json", "engine.js"]:
    shutil.copy(teach / "docs" / name, dest / name)
shutil.copy(feedback / "data/source.json", dest / "feedback-source.json")
shutil.copy(teach / "data/checksums.json", dest / "cases-hashes.json")
for path, h in load(teach / "data/checksums.json").items():
    assert hashlib.sha256((teach / "data" / path).read_bytes()).hexdigest() == h
flights = {(r["carrier"], r["origin"]): r for r in read(teach / "data/flights.csv")}
assert sum(int(r["scheduled"]) for r in flights.values()) == 615497
app = {(r["department"], r["group"]): r for r in read(teach / "data/admissions.csv")}
c = load(dest / "cases.json")
a = c["training"]
for i, g in enumerate(a["groups"]):
    for j, d in enumerate(a["strata"]):
        x = app[d, g]
        assert a["cells"][i][j] == [int(x["admitted"]), int(x["admitted"]) + int(x["rejected"])]
assert sum(n for row in a["cells"] for y, n in row) == 4526
proof = {}
for d, carriers in zip(c["transfer"], [["AA", "WN"], ["UA", "DL"]]):
    for i, g in enumerate(carriers):
        for j, apt in enumerate(d["airports"]):
            x = flights[g, apt]
            a, b = d["cells"][i][j]
            assert a == int(x["on_time"]) and b - a == int(x["late"])
            assert all(int(x[k]) == v for k, v in d["excluded"][i][j].items())
    raw = [sum(y for y, n in r) / sum(n for y, n in r) for r in d["cells"]]
    adj = [st.mean(y / n for y, n in r) for r in d["cells"]]
    proof[d["id"]] = [100 * (x[0] - x[1]) for x in [raw, adj]]
cl = {int(x["course"]): x for x in read(feedback / "data/classes.csv")}
assert sum(int(x["n"]) for x in cl.values()) == 2081


def typed(x):
    return {
        k: (
            v
            if k in ["rule", "unit", "method", "format", "population"]
            else (int(v) if v.isdigit() else float(v))
        )
        for k, v in x.items()
    }


z = feedback / "results"
rows = [typed(x) for x in read(z / "size-scale-courses.csv")]
splits = [typed(x) for x in read(z / "size-scale-splits.csv")]
bench = [typed(x) for x in read(z / "metrics.csv") if x["population"] == "all"]
for x in rows:
    y = cl[x["course"]]
    assert (
        x["site"] == int(y["site"])
        and x["n"] == int(y["n"])
        and abs(x["observed"] - float(y["total"]) / x["n"]) < 1e-8
    )
    assert x["covered"] == int(x["lower"] <= x["observed"] <= x["upper"])
    x["format"] = y["format"]
for v in [y for y in splits if y["seed"] == 0]:
    a = [x for x in rows if all(x[k] == v[k] for k in ["unit", "rule", "target"])]
    assert (
        len(a) == 38
        and len(set(x["site"] for x in a)) == 15
        and sum(x["covered"] for x in a) == v["covered"]
    )
    assert (
        sum(all(x["covered"] for x in a if x["site"] == j) for j in range(1, 16))
        == v["fully_covered"]
    )
    for k in ["score", "width"]:
        assert (
            abs(st.mean(st.mean(x[k] for x in a if x["site"] == j) for j in range(1, 16)) - v[k])
            < 1e-5
        )
for m in bench:
    a = [
        x
        for x in read(z / "predictions.csv")
        if x["population"] == "all" and x["method"] == m["method"]
    ]
    assert (
        len(a) == 38
        and abs(st.mean(abs(float(x["observed"]) - float(x["predicted"])) for x in a) - m["mae"])
        < 1e-8
    )
assert len(rows) == 456 and len(splits) == 132
save("classrooms.json", dict(points=rows, splits=splits, bench=bench))
print("4,526 Berkeley applications, 615,497 BTS rows. Gaps in points", proof)
print(
    "Verified 456 intervals at 12 settings against course-level aggregates and 190 prediction errors. 132 partition summaries."
)
print(
    [
        (x["unit"], x["rule"], x["covered"], x["fully_covered"], x["width"])
        for x in splits
        if x["target"] == 75 and x["seed"] == 0
    ]
)
