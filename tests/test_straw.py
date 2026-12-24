import json
import subprocess
from math import hypot
from pathlib import Path

import pytest
import yaml

from straw.model import PLANS, compare, land, place, run, season

ROOT = Path(__file__).resolve().parents[1]
C = yaml.safe_load((ROOT / "config.yml").read_text())


def test_all_straw_is_accounted_for():
    for p in PLANS:
        log = []
        r = run(C, 3, p, log=log)
        left = sum(log[-1]["stock"]) + log[-1]["store"]
        milled = 365 * C["mill"] if p == "mix" else 0
        assert r["bought"] == pytest.approx(r["days"] * C["need"] - milled + r["lost"] + left)


def test_nobody_collects_before_harvest_or_after_the_field_is_cleared():
    v, _ = season(C, 2)
    log = []
    run(C, 2, "covered", log=log)
    for day, x in enumerate(log):
        for a, _ in x["moves"]:
            assert a < 0 or v[a]["start"] <= day < v[a]["start"] + C["window"]


def test_depots_from_clustering_are_close_to_the_villages():
    far = lambda d: sum(min(hypot(v["x"] - x, v["y"] - y) for x, y in d) for v in land(C))
    assert far(place(C)) < 0.6 * far([(0, 0)])


def test_more_trucks_never_shorten_the_year():
    c = {**C, "years": 5}
    a, b = compare({**c, "trucks": 24}), compare({**c, "trucks": 48})
    assert all(b[p]["days"] >= a[p]["days"] for p in PLANS)


def test_covers_reduce_the_loss():
    r = compare({**C, "years": 5})
    assert r["covered"]["lost"] < 0.75 * r["open"]["lost"]


def test_web_page_gives_the_same_answers():
    js = "import{average,place,PLANS}from'./web/model.js';const c=JSON.parse(process.argv[1]);console.log(JSON.stringify([place(c),PLANS.map(p=>average(c,p))]))"
    c = {**C, "years": 6}
    d, got = json.loads(subprocess.run(["node", "--input-type=module", "-e", js, json.dumps(c)], cwd=ROOT, capture_output=True, text=True, check=True).stdout)
    assert [q for p in d for q in p] == pytest.approx([q for p in place(C) for q in p])
    for g, w in zip(got, compare(c).values()):
        assert g == pytest.approx(w)
