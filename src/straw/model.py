"""One harvest has to feed a plant for a year. Four plans for collecting and keeping the straw.
web/model.js is the same model."""
from math import ceil, floor, hypot

PLANS = ["direct", "open", "covered", "mix"]


class Rng:
    def __init__(self, seed):
        self.s = seed & 0xFFFFFFFF

    def u(self):
        self.s = self.s + 0x6D2B79F5 & 0xFFFFFFFF
        t = (self.s ^ self.s >> 15) * (self.s | 1) & 0xFFFFFFFF
        t ^= t + ((t ^ t >> 7) * (t | 61) & 0xFFFFFFFF) & 0xFFFFFFFF
        return (t ^ t >> 14) / 4294967296


def land(c):
    """Villages keep their place every year. (0, 0) is the plant."""
    r, out, h = Rng(12), [], c["region"] / 2
    while len(out) < c["villages"]:
        x, y = (r.u() * 2 - 1) * h, (r.u() * 2 - 1) * h
        if hypot(x, y) > 7 and all(hypot(x - v["x"], y - v["y"]) > 6 for v in out):
            out.append({"x": x, "y": y})
    return out


def season(c, year):
    r, (lo, hi) = Rng(year * 6151 + 9), c["straw"]
    v = [{**p, "tonnes": lo + (hi - lo) * r.u(), "start": floor(r.u() * c["harvest"])} for p in land(c)]
    return v, [r.u() < c["rain_in_harvest"] for _ in range(c["harvest"] + c["window"])]


def place(c, n=None):
    """Put depots in the middle of groups of villages (k-means clustering)."""
    v, n = land(c), n or c["depots"]
    d = [min(v, key=lambda p: hypot(p["x"], p["y"]))]
    while len(d) < n:
        d.append(max(v, key=lambda p: min(hypot(p["x"] - q["x"], p["y"] - q["y"]) for q in d)))
    d = [(p["x"], p["y"]) for p in d]
    for _ in range(40):
        groups = [[] for _ in d]
        for p in v:
            groups[min(range(n), key=lambda i: hypot(p["x"] - d[i][0], p["y"] - d[i][1]))].append(p)
        d = [(sum(p["x"] for p in g) / len(g), sum(p["y"] for p in g) / len(g)) if g else q for g, q in zip(groups, d)]
    return d


def trip(c, a, b):
    return 2 * hypot(a[0] - b[0], a[1] - b[1]) * c["winding"] / c["speed"] + c["turn"]


def run(c, year, plan, depots=None, log=None):
    v, rain = season(c, year)
    spots = [(0.0, 0.0)] if plan == "direct" else depots or place(c)
    cover, mill, direct = plan in ("covered", "mix"), c["mill"] if plan == "mix" else 0, plan == "direct"
    stock, store = [0.0] * len(spots), 0.0
    left = [p["tonnes"] for p in v]
    way = []
    for p in v:
        i = min(range(len(spots)), key=lambda k: trip(c, (p["x"], p["y"]), spots[k]))
        way.append((trip(c, (p["x"], p["y"]), spots[i]), i))
    order = sorted(range(len(v)), key=lambda i: way[i][0])
    home = [trip(c, s, (0, 0)) for s in spots]
    near = sorted(range(len(spots)), key=lambda i: home[i])
    want = (c["need"] - mill) * 365 * c["spare"]
    bought = lost = hours = touched = fed = milled = 0.0
    for day in range(365):
        free, moves = c["trucks"] * c["hours"], []
        if not direct:      # first keep the plant supplied from the depots
            for i in near:
                while store < c["buffer"] * c["need"] and stock[i] > 0 and free >= home[i]:
                    q = min(c["load"], stock[i])
                    stock[i] -= q
                    store += q
                    touched += q
                    free -= home[i]
                    hours += home[i]
                    moves.append((-1, i))
        if day < len(rain) and not rain[day]:
            for i in order:
                if v[i]["start"] <= day < v[i]["start"] + c["window"] and left[i] > 0 and bought < want:
                    h, k = way[i]
                    n = min(floor(free / h), ceil(left[i] / c["load"]))
                    if n:
                        q = min(left[i], n * c["load"])
                        left[i] -= q
                        bought += q
                        touched += q
                        free -= n * h
                        hours += n * h
                        if direct:
                            store += q
                        else:
                            stock[k] += q
                        moves.append((i, k))
        wet = c["monsoon"][0] <= day < c["monsoon"][1]
        rate = c["loss"][("covered" if cover else "open") + ("_wet" if wet else "")]
        gone = (sum(stock) + store) * rate
        lost += gone
        stock = [s * (1 - rate) for s in stock]
        store *= 1 - rate
        use = min(store, c["need"] - mill)
        store -= use
        fed += use + mill
        milled += mill
        if log is not None:
            log.append({"stock": stock[:], "store": store, "left": left[:], "moves": moves, "fed": use + mill, "wet": wet})
    k = c["cost"]
    cost = bought * k["straw"] + hours * k["truck_hour"] + touched * k["touch"] + milled * k["mill"] + (bought * k["cover"] if cover else 0) + (0 if direct else len(spots) * k["depot"])
    return {"days": fed / c["need"], "cost": cost / fed, "bought": bought, "lost": lost}


def compare(c, depots=None):
    out = {}
    for p in PLANS:
        r = [run(c, y, p, depots) for y in range(1, c["years"] + 1)]
        out[p] = {k: sum(x[k] for x in r) / len(r) for k in ("days", "cost", "bought", "lost")}
        out[p]["worst"] = min(x["days"] for x in r)
    return out
