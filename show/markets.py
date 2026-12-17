"""Where every number on Goldberg's Billions comes from. Nothing here is ever estimated, filled in or guessed.

A number has a source, a day it's for, and a check that it's believable. If a source doesn't answer, its numbers get old, say so by their date, and then come off the air.

Free, official, and fine to show in public: the US Treasury, the Federal Reserve, the Energy Information Administration and the Bureau of Labor Statistics (the last three through the St. Louis Fed's FRED), the European Central Bank, and companies' own filings at the SEC.
With a free CoinMarketCap key: crypto. With a Twelve Data key on a plan that allows public display: stock prices. Without those keys the show doesn't mention either one's price."""
import calendar, csv, datetime as dt, html, io, json, os, re, time, urllib.parse, urllib.request, xml.etree.ElementTree as ET
from .settings import control_key
UA = "Tiny Mana Studios (thepuppet.network) " + os.environ.get("CONTACT_EMAIL", "").strip(); UA = UA.strip(); FETCH = [None]                                       # the tests put a stand-in for the internet here
def get(url, kind="text", headers=None, most=12_000_000):
    if FETCH[0]: return FETCH[0](url, kind)
    r = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Encoding": "identity", **(headers or {})})
    with urllib.request.urlopen(r, timeout=40) as f: b = f.read(most + 1)
    if len(b) > most: raise ValueError("too big")
    return json.loads(b) if kind == "json" else b if kind == "raw" else b.decode("utf-8", "replace")


class Odd(ValueError): pass
day = lambda s: dt.date.fromisoformat(s[:10]); short = lambda d: f"{d:%b} {d.day}"
# id: (name on screen, how she's said aloud, unit, decimals, source, days until it's too old to show, biggest believable one-day move)
WHAT = {
  "ust10": ("US 10-year yield", "the ten-year Treasury yield", "%", 2, "US Treasury", 5, .8), "ust2": ("US 2-year yield", "the two-year Treasury yield", "%", 2, "US Treasury", 5, .9), "ust30": ("US 30-year yield", "the thirty-year Treasury yield", "%", 2, "US Treasury", 5, .8), "ust3m": ("US 3-month bill", "the three-month Treasury bill", "%", 2, "US Treasury", 5, 1.),
  "eur": ("1 euro", "the euro", "$", 4, "European Central Bank", 5, .06), "gbp": ("1 British pound", "the British pound", "$", 4, "European Central Bank", 5, .08), "jpy": ("$1 in Japanese yen", "the dollar, in yen", "¥", 2, "European Central Bank", 5, .08), "cny": ("$1 in Chinese yuan", "the dollar, in yuan", "", 3, "European Central Bank", 5, .05), "cad": ("$1 in Canadian dollars", "the US dollar, in Canadian dollars", "C$", 4, "European Central Bank", 5, .06), "mxn": ("$1 in Mexican pesos", "the dollar, in Mexican pesos", "", 2, "European Central Bank", 5, .1), "inr": ("$1 in Indian rupees", "the dollar, in Indian rupees", "₹", 2, "European Central Bank", 5, .05), "chf": ("$1 in Swiss francs", "the dollar, in Swiss francs", "", 4, "European Central Bank", 5, .08), "aud": ("1 Australian dollar", "the Australian dollar", "$", 4, "European Central Bank", 5, .08), "krw": ("$1 in Korean won", "the dollar, in Korean won", "₩", 0, "European Central Bank", 5, .08), "brl": ("$1 in Brazilian reais", "the dollar, in Brazilian reais", "R$", 2, "European Central Bank", 5, .1),
  "wti": ("Oil, a barrel (WTI)", "a barrel of American oil", "$", 2, "EIA, via FRED", 11, .3), "brent": ("Oil, a barrel (Brent)", "a barrel of Brent, the international one", "$", 2, "EIA, via FRED", 11, .3), "henry": ("Natural gas (Henry Hub)", "natural gas", "$", 2, "EIA, via FRED", 11, .9), "gas": ("Gas, a US gallon", "a gallon of gas, on average across America", "$", 2, "EIA, via FRED", 12, .25),
  "fed": ("Fed funds target, top", "the Federal Reserve's target rate, the top of the range", "%", 2, "Federal Reserve, via FRED", 8, 1.6), "debt": ("US national debt", "the national debt", "$T", 3, "US Treasury", 9, .03), "cpi": ("US inflation, a year", "inflation, over the past year", "%", 1, "BLS, via FRED", 80, 2.), "jobless": ("US unemployment", "the unemployment rate", "%", 1, "BLS, via FRED", 80, 5.),
  "btc": ("Bitcoin", "one Bitcoin", "$", 0, "CoinMarketCap", .05, .5), "eth": ("Ether", "one Ether", "$", 0, "CoinMarketCap", .05, .5)}
PCT = {"%"}; RISE_IS_BAD = {"cpi", "jobless", "gas", "debt"}
STOCKS = "SPY QQQ DIA AAPL MSFT NVDA AMZN GOOGL META TSLA BRK.B JPM WMT DIS KO MCD NKE SBUX".split()
STOCK_NAME = {"SPY": ("S&P 500 fund (SPY)", "the big S and P 500 fund"), "QQQ": ("Nasdaq-100 fund (QQQ)", "the Nasdaq one hundred fund"), "DIA": ("Dow fund (DIA)", "the Dow fund")}


class Board:
    def __init__(s, keep=None, kept=None): s.Q, s.keep, s.kept, s.news, s.filings = {}, keep or (lambda k, v: None), kept or (lambda k: (None, 0)), [], {}; s.stock = {}; s.load()
    def load(s):
        v, _ = s.kept("board")
        for k, q in (v or {}).items():
            if k in WHAT: s.Q[k] = q
        s.filings = s.kept("filings")[0] or {}; s.news = s.kept("news")[0] or []
    def put(s, k, pts):
        """pts: [(ISO date or time, value)], oldest first. A move that can't be real is refused, and the old number stays until it's too old."""
        pts = [(a, float(b)) for a, b in pts if b is not None]
        if not pts: raise Odd(f"{k}: nothing in it")
        n, _, u, d, src, _, big = WHAT[k]
        if len(pts) > 1:
            a, b = pts[-2][1], pts[-1][1]; mv = abs(b - a) if u in PCT else abs(b / a - 1) if a else 9
            if mv > big: raise Odd(f"{n} moved further in a day than it could have ({a} to {b})")
        if pts[-1][1] <= 0 and k not in ("henry", "wti", "ust3m", "ust2", "cpi"): raise Odd(f"{n} came back as {pts[-1][1]}")
        s.Q[k] = {"pts": pts[-90:], "got": time.time()}; s.keep("board", s.Q)
    def ok(s, k, now=None):
        q = s.Q.get(k)
        if not q: return False
        now = now or time.time(); a = q["pts"][-1][0]; at = dt.datetime.fromisoformat(a).timestamp() if "T" in a else calendar.timegm(day(a).timetuple()) + 86400; return now - at < WHAT[k][5] * 86400
    def read(s, k):
        """One number, ready to show and to say: {name, v, value, change, dir, date, said...}. None when there isn't one fit to show."""
        if not s.ok(k): return None
        P = s.Q[k]["pts"]; v = P[-1][1]; p = P[-2][1] if len(P) > 1 else None; n, said, u, d, src, _, _ = WHAT[k]; live = "T" in P[-1][0]; D = dt.datetime.fromisoformat(P[-1][0]) if live else day(P[-1][0]); r = {"id": k, "name": n, "said": said, "v": v, "value": show(v, u, d), "src": src, "date": short(D), "day": D, "unit": u, "bad": k in RISE_IS_BAD, "dir": 0, "change": "", "diff": None}
        if live: p = s.Q[k].get("ago")
        if p:
            x = round(v - p, 4) if u in PCT else round((v / p - 1) * 100, 2); r["diff"] = x; r["dir"] = (x > 0) - (x < 0); r["change"] = (f"{x:+.{d}f}" if u in PCT else f"{x:+.2f}%" if abs(x) < 10 else f"{x:+.1f}%") if x else "no change"; r["prev"] = short(day(P[-2][0])) if not live else "24 hours ago"
            if not re.search(r"[1-9]", r["change"]): r["change"], r["dir"] = "no change", 0
            if k in ("cpi", "jobless", "fed"): r["prev"] = f"{day(P[-2][0]):%B}"
            if k in ("cpi", "jobless"): r["date"] = f"{D:%b %Y}"
        return r
    def all(s, ids): return [r for r in map(s.read, ids) if r]

    # ---- the sources
    def treasury(s):
        t = dt.date.today(); P = {}
        for y in ([t.year - 1] if t.month < 4 else []) + [t.year]:
            X = get(f"https://home.treasury.gov/resource-center/data-chart-center/interest-rates/pages/xml?data=daily_treasury_yield_curve&field_tdr_date_value={y}")
            for e in re.findall(r"<m:properties>(.*?)</m:properties>", X, re.S):
                D = re.search(r"<d:NEW_DATE[^>]*>([\d-]{10})", e)
                for k, f in (("ust3m", "BC_3MONTH"), ("ust2", "BC_2YEAR"), ("ust10", "BC_10YEAR"), ("ust30", "BC_30YEAR")):
                    m = re.search(rf"<d:{f} [^>]*>([\d.-]+)<", e)
                    if D and m: P.setdefault(k, {})[D[1]] = m[1]
        if "ust10" not in P: raise Odd("no yields in the Treasury's file")
        for k, v in P.items(): s.put(k, sorted(v.items()))
    def ecb(s):
        X = ET.fromstring(get("https://www.ecb.europa.eu/stats/eurofxref/eurofxref-hist-90d.xml")); N = {}
        for c in X.iter():
            if c.tag.endswith("Cube") and "time" in c.attrib: N[c.attrib["time"]] = {x.attrib["currency"]: float(x.attrib["rate"]) for x in c if "rate" in x.attrib}
        if not N: raise Odd("no rates in the ECB's file")
        D = sorted(N)
        for k in ("eur", "gbp", "jpy", "cny", "cad", "mxn", "inr", "chf", "aud", "krw", "brl"):
            c = k.upper(); f = (lambda r: r["USD"]) if k == "eur" else (lambda r: r["USD"] / r[c]) if k in ("gbp", "aud") else (lambda r: r[c] / r["USD"]); pts = [(d, round(f(N[d]), 6)) for d in D if "USD" in N[d] and (k == "eur" or c in N[d])]
            if pts: s.put(k, pts)
    def fred(s, id, days=150):
        out = []
        for r in csv.reader(io.StringIO(get(f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={id}&cosd={dt.date.today() - dt.timedelta(days=days)}"))):
            if len(r) == 2 and re.fullmatch(r"\d{4}-\d\d-\d\d", r[0]) and re.fullmatch(r"-?[\d.]+", r[1]) and r[1] != ".": out.append((r[0], float(r[1])))
        if not out: raise Odd(f"nothing from FRED for {id}")
        return out
    def energy(s):
        for k, i in (("wti", "DCOILWTICO"), ("brent", "DCOILBRENTEU"), ("henry", "DHHNGSP"), ("gas", "GASREGW")): s.put(k, s.fred(i))
    def economy(s):
        s.put("fed", s.fred("DFEDTARU")); s.put("jobless", s.fred("UNRATE", 900)); P = s.fred("CPIAUCNS", 1500); V = dict(P); out = []
        for d, v in P:
            y = f"{int(d[:4]) - 1}{d[4:]}"
            if y in V: out.append((d, round((v / V[y] - 1) * 100, 1)))
        s.put("cpi", out)
    def debt(s): R = get("https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v2/accounting/od/debt_to_penny?sort=-record_date&page%5Bsize%5D=80", "json")["data"]; s.put("debt", [(r["record_date"], float(r["tot_pub_debt_out_amt"]) / 1e12) for r in reversed(R) if r["tot_pub_debt_out_amt"] not in (None, "null")])
    def crypto(s):
        key = os.environ.get("CMC_KEY") or control_key("coinmarketcap")
        if not key and not FETCH[0]: return
        D = get("https://pro-api.coinmarketcap.com/v2/cryptocurrency/quotes/latest?symbol=BTC,ETH", "json", {"X-CMC_PRO_API_KEY": key})["data"]
        for k, c in (("btc", "BTC"), ("eth", "ETH")):
            x = D[c][0] if isinstance(D[c], list) else D[c]; u = x["quote"]["USD"]; at = u["last_updated"].replace("Z", "+00:00"); old = [p for p in (s.Q.get(k) or {}).get("pts", []) if p[0] < at]
            if len(old) > 1 and dt.datetime.fromisoformat(at).timestamp() - dt.datetime.fromisoformat(old[-2][0]).timestamp() < 3000: old = old[:-1]          # one kept point an hour, plus the newest
            s.put(k, old + [(at, float(u["price"]))]); s.Q[k]["ago"] = float(u["price"]) / (1 + float(u["percent_change_24h"]) / 100)
    def stocks(s):
        key = os.environ.get("TWELVEDATA_KEY") or control_key("twelvedata")
        if not key and not FETCH[0]: s.stock = {}; return
        D = get("https://api.twelvedata.com/quote?symbol=" + urllib.parse.quote(",".join(STOCKS)) + "&apikey=" + key, "json")
        if D.get("status") == "error": raise Odd("Twelve Data said: " + str(D.get("message"))[:120])
        for k, q in D.items():
            if not isinstance(q, dict) or q.get("status") == "error" or not q.get("close"): continue
            v, p = float(q["close"]), float(q["previous_close"]); x = (v / p - 1) * 100
            if v <= 0 or abs(x) > 45: continue
            s.stock[k] = {"id": k, "name": STOCK_NAME.get(k, (q.get("name", k)[:26],))[0], "said": STOCK_NAME.get(k, ("", re.sub(r",? (?:Inc|Corp(?:oration)?|Company|Co|Platforms|Class [A-Z]).*", "", q.get("name", k))))[1], "v": v, "value": f"${v:,.2f}", "change": f"{x:+.2f}%", "diff": round(x, 2), "dir": (x > 0) - (x < 0), "date": short(day(q["datetime"])), "day": day(q["datetime"]), "open": bool(q.get("is_market_open")), "src": "Twelve Data", "bad": False, "unit": "$", "prev": "the last close", "got": time.time()}
    def shares(s): return [q for q in s.stock.values() if time.time() - q["got"] < 1800 and (dt.date.today() - q["day"]).days < 5]

    FEEDS = [("NPR", "https://feeds.npr.org/1006/rss.xml"), ("Deutsche Welle", "https://rss.dw.com/rdf/rss-en-bus"), ("The Federal Reserve", "https://www.federalreserve.gov/feeds/press_all.xml"), ("The SEC", "https://www.sec.gov/news/pressreleases.rss"), ("The European Central Bank", "https://www.ecb.europa.eu/rss/press.html")]
    # nothing here is ever a punchline: deaths, courts, politics and people's private lives are left to TPN News
    NOT = re.compile(r"\b(?:kill\w*|dead|die[sd]?|death\w*|murder\w*|shoot\w*|shot|war|attack\w*|terror\w*|hostage\w*|suicid\w*|abus\w*|rape\w*|assault\w*|earthquake|flood\w*|crash(?:es|ed)? (?:kill|into)|Trump\w*|Biden|Harris|Vance|Republican\w*|Democrat\w*|election\w*|Congress\w*|senat\w*|senator\w*|hearing|lawmaker\w*|White House|president(?:ial)?|minister\w*|secretary|Lutnick|Bessent|Powell|Warsh|parliament\w*|protest\w*|enforcement action|former employee|prohibition|settle[sd]?|penalt\w+|tariff\w*|sanction\w*|Gaza|Israel\w*|Palestin\w*|Ukrain\w*|Russia\w*|abortion|immigra\w*|lawsuit\w*|sue[sd]?|charged|guilty|fraud|indict\w*|obituar\w*|layoffs?|laid off|job cuts?|strike|cancer|famine|hunger|poverty|homeless\w*)\b", re.I)
    def headlines(s):
        L, bad = [], []
        for who, u in s.FEEDS:
            try:
                X = ET.fromstring(get(u, "raw")); n = 0
                for it in X.iter():
                    if it.tag.rsplit("}", 1)[-1] != "item": continue
                    f = {c.tag.rsplit("}", 1)[-1]: html.unescape((c.text or "").strip()) for c in it}; t = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", f.get("title", ""))).strip(); at = when(f.get("pubDate") or f.get("date") or ""); about = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", f.get("description", ""))).strip()
                    if not t or not at or not 18 < len(t) < 125 or time.time() - at > 4 * 86400 or at > time.time() + 7200 or s.NOT.search(t + " " + about[:300]): continue
                    L.append({"id": f.get("link") or t, "who": who, "text": t.rstrip("."), "about": about[:500], "url": f.get("link", ""), "at": at}); n += 1
                    if n >= 12: break
            except Exception as e: bad.append(f"{who} ({type(e).__name__})")
        if not L and bad: raise Odd("no headlines from " + ", ".join(bad))
        s.news = sorted(L, key=lambda x: -x["at"])[:40]; s.keep("news", s.news)

    # ---- what companies told the SEC
    def company(s, ticker, name):
        """The latest quarter or year a company has reported, with the same stretch a year earlier beside it. Straight from its own filing."""
        ids = s.kept("ciks")[0]
        if not ids: ids = {v["ticker"]: v["cik_str"] for v in get("https://www.sec.gov/files/company_tickers.json", "json").values()}; s.keep("ciks", ids)
        cik = ids.get(ticker)
        if not cik: raise Odd(f"the SEC doesn't list {ticker}")
        def facts(tag):
            try: J = get(f"https://data.sec.gov/api/xbrl/companyconcept/CIK{cik:010d}/us-gaap/{tag}.json", "json")
            except urllib.error.HTTPError as e:
                if e.code == 404: return []
                raise
            out = []
            for f in J.get("units", {}).get("USD", []):
                if "start" in f and f["form"] in ("10-Q", "10-K"): n = (day(f["end"]) - day(f["start"])).days; n2 = "quarter" if 80 <= n <= 100 else "year" if 350 <= n <= 380 else ""; n2 and out.append({**f, "span": n2})
            return out
        rev = max((facts(t) for t in ("RevenueFromContractWithCustomerExcludingAssessedTax", "Revenues", "SalesRevenueNet")), key=lambda L: max((f["end"] for f in L), default="")); net = facts("NetIncomeLoss")
        if not rev or not net: raise Odd(f"{name}'s filing doesn't give both numbers in the usual place")
        pick = max((f for f in net if any(r["start"] == f["start"] and r["end"] == f["end"] for r in rev)), key=lambda f: (f["end"], f["span"] == "quarter", f["filed"]), default=None)
        if not pick or (dt.date.today() - day(pick["end"])).days > 220: raise Odd(f"nothing recent from {name}")
        def near(L, f): e = day(f["end"]); return next((x for x in sorted(L, key=lambda x: x["filed"], reverse=True) if x["span"] == f["span"] and abs((e - day(x["end"])).days - 364) < 12), None)
        r = next(x for x in sorted(rev, key=lambda x: x["filed"], reverse=True) if x["start"] == pick["start"] and x["end"] == pick["end"]); r0, n0 = near(rev, pick), near(net, pick)
        if r["val"] <= 0 or abs(pick["val"]) > r["val"] * 3: raise Odd(f"{name}'s numbers don't add up")
        acc = pick["accn"].replace("-", ""); out = {"ticker": ticker, "name": name, "span": pick["span"], "start": pick["start"], "end": pick["end"], "filed": pick["filed"], "form": pick["form"], "rev": r["val"], "rev0": r0 and r0["val"], "net": pick["val"], "net0": n0 and n0["val"], "url": f"https://www.sec.gov/Archives/edgar/data/{cik}/{acc}/", "got": time.time()}; s.filings[ticker] = out; s.keep("filings", s.filings); return out


def when(t):
    for f in ("%a, %d %b %Y %H:%M:%S %z", "%Y-%m-%dT%H:%M:%S%z", "%a, %d %b %Y %H:%M:%S %Z", "%Y-%m-%dT%H:%M:%SZ", "%Y-%m-%d"):
        try: d = dt.datetime.strptime(t.strip().replace("EDT", "-0400").replace("EST", "-0500"), f); return (d if d.tzinfo else d.replace(tzinfo=dt.timezone.utc)).timestamp()
        except ValueError: pass
    return 0
def show(v, u, d): return f"${v:,.{d}f} trillion" if u == "$T" else f"{v:,.{d}f}%" if u == "%" else f"{u}{v:,.{d}f}"
def big(v):
    """A large sum the way it's said: 94.9 billion dollars."""
    a = abs(v); s = f"{a / 1e12:.2f} trillion" if a >= 1e12 else f"{a / 1e9:.1f} billion" if a >= 1e9 else f"{a / 1e6:.0f} million"; return s.replace(".0 ", " ")
