"""Makes the website's files.   python tools/site.py            the disasters and explainers, from the scripts (site/data.json)
                              python tools/site.py numbers    today's official numbers (site/market.json). GitHub runs this one every weekday."""
import datetime as dt, glob, json, os, re, sys, tempfile
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); sys.path.insert(0, ROOT); os.environ.update(SHOW_SILENT="1", SHOW_HOME=tempfile.mkdtemp())
from show import markets as M, program as P, script
def save(n, d): json.dump(d, open(os.path.join(ROOT, "site", n), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
if sys.argv[1:] == ["numbers"]:
    # only sources that are free for anybody to republish. Never stocks or crypto: those licences don't cover a website
    GROUPS = [("Interest rates", ("fed", "ust3m", "ust2", "ust10", "ust30")), ("Currencies", ("eur", "gbp", "jpy", "cny", "cad", "mxn", "inr", "chf", "aud", "krw", "brl")), ("Energy", ("wti", "brent", "henry", "gas")), ("The economy", ("cpi", "jobless", "debt"))]
    old = os.path.join(ROOT, "site", "market.json"); was = json.load(open(old, encoding="utf-8")) if os.path.exists(old) else {}; b = M.Board(None, lambda k: (was.get("raw"), 0) if k == "board" else (None, 0)); bad = []
    for n, f in (("Treasury", b.treasury), ("ECB", b.ecb), ("energy", b.energy), ("economy", b.economy), ("debt", b.debt)):
        try: f()
        except Exception as e: bad.append(f"{n}: {e}"[:200])
    G = []
    for n, ids in GROUPS:
        R = [{"id": r["id"], "name": r["name"], "value": r["value"], "change": r["change"], "dir": r["dir"], "prev": r.get("prev", ""), "date": r["date"], "src": r["src"], "unit": r["unit"]} for r in b.all(ids)]
        if R: G.append({"name": n, "rows": R})
    print("\n".join(bad) or "every source answered"); print({g["name"]: [(r["name"], r["value"], r["date"]) for r in g["rows"]] for g in G})
    if not G: sys.exit("nothing came back, so the old numbers stay")
    save("market.json", {"made": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%MZ"), "groups": G, "raw": b.Q}); sys.exit()
out = {"poor": [], "explains": []}
for f in sorted(glob.glob(os.path.join(ROOT, "episodes", "shelf", "*.txt"))):
    s = script.load(f)
    if s["kind"] in out: out[s["kind"]].append({"id": os.path.basename(f)[:-4], "title": s["title"], "panels": list(s["panels"].values()), "lines": [[l["text"], l.get("std", "")] for l in s["lines"] if l["who"] != "do"], "sources": s.get("sources", [])})
save("data.json", out); print({k: len(v) for k, v in out.items()}, {p["type"] for v in out.values() for s in v for p in s["panels"]})
