"""Run with: npm test. Uses a stand-in for the internet and for Claude, so it costs nothing and needs no connection."""
import datetime as dt, json, os, re, sys, tempfile, time, unittest, urllib.error
os.environ.update(SHOW_SILENT="1", SHOW_HOME=tempfile.mkdtemp()); sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from show import engine as E, markets as M, program as PR, script, writer
T = dt.date.today(); DAYS = [T - dt.timedelta(days=i) for i in range(90, 0, -1)]; DAYS = [d for d in DAYS if d.weekday() < 5]; BREAK = {}
def treasury(): return "<feed>" + "".join(f'<m:properties><d:NEW_DATE m:type="Edm.DateTime">{d}T00:00:00</d:NEW_DATE><d:BC_3MONTH m:type="Edm.Double">4.39</d:BC_3MONTH><d:BC_2YEAR m:type="Edm.Double">4.7{i % 5}</d:BC_2YEAR><d:BC_10YEAR m:type="Edm.Double">{BREAK.get("ust", 4.85 + (i % 6) / 100) if i == len(DAYS) - 1 else 4.85 + (i % 6) / 100:.2f}</d:BC_10YEAR><d:BC_30YEAR m:type="Edm.Double">5.30</d:BC_30YEAR></m:properties>' for i, d in enumerate(DAYS)) + "</feed>"
def ecb(): return '<?xml version="1.0"?><g:Envelope xmlns:g="http://www.gesmes.org/xml/2002-08-01" xmlns="http://www.ecb.int/vocabulary/2002-08-01/eurofxref"><Cube>' + "".join(f'<Cube time="{d}">' + "".join(f'<Cube currency="{c}" rate="{r * (1 + (i % 4) / 1000):.4f}"/>' for c, r in dict(USD=1.0711, JPY=172.65, GBP=.867, CNY=7.8, CAD=1.48, MXN=19.9, INR=92.1, CHF=.94, AUD=1.65, KRW=1490, BRL=5.9).items()) + "</Cube>" for i, d in reversed(list(enumerate(DAYS)))) + "</Cube></g:Envelope>"
def concept(tag):
    q = [dt.date(T.year - 1, 1, 1) + dt.timedelta(days=91 * i) for i in range(9)]; out = []
    for i, a in enumerate(q[:-1]):
        b = a + dt.timedelta(days=90)
        if b < T - dt.timedelta(days=20): out.append({"start": str(a), "end": str(b), "val": (9e10 if "Rev" in tag else 2.4e10) * (1 + i / 50), "accn": f"0000320193-26-{i:06d}", "form": "10-Q", "filed": str(b + dt.timedelta(days=30))})
    return {"units": {"USD": out}}
def net(url, kind):
    for k in BREAK:
        if k in url: raise OSError("down")
    if "treasury.gov/resource" in url: return treasury()
    if "eurofxref" in url: return ecb()
    if "fredgraph" in url:
        i = re.search(r"id=(\w+)", url)[1]; base = {"DCOILWTICO": 77.73, "DCOILBRENTEU": 81, "DHHNGSP": 3.9, "GASREGW": 3.41, "DFEDTARU": 4.5}.get(i)
        if base: return f"observation_date,{i}\n" + "\n".join(f"{d},{base * (1 + (n % 3) / 200):.2f}" if n % 17 else f"{d}," for n, d in enumerate(DAYS))
        m = [dt.date(T.year + (T.month - k - 1) // 12, (T.month - k - 1) % 12 + 1, 1) for k in range(40, 0, -1)]; return f"observation_date,{i}\n" + "\n".join(f"{d},{(300 * 1.0025 ** n) if i == 'CPIAUCNS' else 4.3:.3f}" for n, d in enumerate(m))
    if "debt_to_penny" in url: return {"data": [{"record_date": str(d), "tot_pub_debt_out_amt": str(40.8e12 + i * 1e10)} for i, d in reversed(list(enumerate(DAYS)))]}
    if "coinmarketcap" in url: return {"data": {c: [{"quote": {"USD": {"price": p, "percent_change_24h": -2.5, "last_updated": dt.datetime.now(dt.timezone.utc).isoformat().replace("+00:00", "Z")}}}] for c, p in (("BTC", 88123.4), ("ETH", 2950.1))}}
    if "twelvedata" in url: return {k: {"symbol": k, "name": "Apple Inc." if k == "AAPL" else k, "close": "101", "previous_close": "100", "datetime": str(T), "is_market_open": True} for k in M.STOCKS}
    if "company_tickers" in url: return {"0": {"cik_str": 320193, "ticker": "AAPL", "title": "Apple Inc."}}
    if "companyconcept" in url:
        if "SalesRevenueNet" in url: raise urllib.error.HTTPError(url, 404, "no", {}, None)
        return concept(url)
    if "wikipedia" in url: return {"query": {"pages": [{"title": "Barings Bank", "extract": "Barings Bank was a British merchant bank based in London, founded in 1762. It was the oldest merchant bank in England. It collapsed in 1995 after suffering losses of £827 million. It was sold for £1 to ING. " * 8}]}}
    if "npr.org" in url: return ('<rss><channel>' + "".join(f'<item><title>{t}</title><pubDate>{time.strftime("%a, %d %b %Y %H:%M:%S +0000", time.gmtime(time.time() - 3600 * (i + 1)))}</pubDate><link>https://www.npr.org/{i}</link><description>About that story, at some length, so there is enough to say about it.</description></item>' for i, t in enumerate(("A blue bucket went viral over the weekend", "Company sued after workers were killed", "What creates a successful entrepreneur", "Two airlines agree to share a lounge"))) + "</channel></rss>").encode()
    raise OSError("not reachable here")
def claude(answers):
    L = list(answers); return lambda body: {"stop_reason": "end_turn", "usage": {"input_tokens": 1000, "output_tokens": 500}, "content": [{"type": "text", "text": json.dumps(L.pop(0))}]}
say = lambda t, std="", **k: {"who": "barry", "text": t, "mood": "warm", "look": "cam", "act": "", "std": std, "do": "", "arg": ""} | k
NEW = {"title": "The Old Bank", "lines": [say("I like an old bank. I like a door that's heavy for no reason, and a man whose whole job is the door.", "satire"), {**say(""), "who": "do", "do": "show", "arg": "card0"}, say("Barings Bank was founded in 1762. It was the oldest merchant bank in England, and nobody thought it could fall over.", "fact"), say("It collapsed in 1995, after losing £827 million. That was more than it had, and it only took one very bad winter.", "fact"), say("And it was sold to ING for £1. One pound, for the whole thing, and the furniture, and the very heavy door.", "fact"), say("So what do we learn from that? We learn that somebody's got to check, and it can't be the same fella who's doing the thing. You want two fellas, and you want them to not go to lunch together.", ""), say("I have eleven people who check on me, and Denise checks on them, and nobody at all checks on Denise. That's how I know it works. I'd never ask her, and I'd never want to find out.", "satire")], "cards": [{"title": "Barings Bank", "rows": [{"label": "Founded", "value": "1762"}, {"label": "Collapsed", "value": "1995"}]}], "timeline": [], "number": {"value": "", "what": ""}, "remember": "", "gags": ["denise"]}
FINE = {k: False for k in ("invented", "mislabeled", "advice", "bad_sums", "unkind", "off_show")} | {"reason": ""}


class Show(unittest.TestCase):
    @classmethod
    def setUpClass(c):
        M.FETCH[0] = net; E.setup(PR); c.P = E.P; c.b = c.P.board
        for f in (c.b.treasury, c.b.ecb, c.b.energy, c.b.economy, c.b.debt, c.b.headlines): f()
        c.b.company("AAPL", "Apple")
    def setUp(s): BREAK.clear()
    def tearDown(s): writer.SEND[0] = None
    def test_numbers_read_right(s):
        r = s.b.read("ust10"); s.assertRegex(r["value"], r"^4\.\d\d%$"); s.assertEqual(r["src"], "US Treasury"); s.assertEqual(s.b.read("eur")["value"][:4], "$1.0"); s.assertAlmostEqual(s.b.read("jpy")["v"], 172.65 / 1.0711, delta=1); s.assertAlmostEqual(s.b.read("gbp")["v"], 1.0711 / .867, delta=.02); s.assertAlmostEqual(s.b.read("cpi")["v"], 3.0, delta=.1); s.assertIn("trillion", s.b.read("debt")["value"])
        for a, b in (("$3.41", "three dollars and forty-one cents"), ("$40.89 trillion", "forty point eight nine trillion dollars"), ("4.9%", "four point nine percent"), ("$94.9 billion", "ninety-four point nine billion dollars"), ("S&P 500", "S and P five hundred")): s.assertEqual(script.say(a), b)
    def test_a_silly_number_is_refused(s):
        before = s.b.read("ust10")["value"]; BREAK["ust"] = 9.9
        with s.assertRaises(M.Odd): s.b.treasury()
        s.assertEqual(s.b.read("ust10")["value"], before, "the old, dated number stays")
    def test_an_old_number_comes_off(s): s.assertTrue(s.b.ok("wti")); s.assertFalse(s.b.ok("wti", time.time() + 14 * 86400)); s.assertFalse(s.b.ok("eur", time.time() + 8 * 86400))
    def test_no_key_no_prices(s):
        s.assertIsNone(s.b.read("btc")); s.assertEqual(s.b.shares(), []); T = json.dumps(s.P.ticker()); s.assertNotIn("Bitcoin", T); s.assertNotIn("S&P", T)
    def test_with_keys(s):
        b = M.Board(); b.crypto(); b.stocks(); r = b.read("btc"); s.assertEqual(r["value"], "$88,123"); s.assertEqual(r["change"], "-2.50%"); s.assertEqual(len(b.shares()), len(M.STOCKS)); s.assertEqual(b.stock["AAPL"]["change"], "+1.00%")
    def test_company(s):
        f = s.b.filings["AAPL"]; s.assertEqual(f["span"], "quarter"); s.assertGreater(f["rev"], f["rev0"]); x = s.P.bets(); t = " ".join(l.get("text", "") for l in x["lines"]); s.assertIn("billion", t); s.assertIn("SEC EDGAR", x["sources"][0]["name"]); s.assertNotRegex(t, r"(?i)\b(?:you should|go) buy\b")
    def test_headlines_leave_the_sad_ones_alone(s): t = [n["text"] for n in s.b.news]; s.assertIn("Two airlines agree to share a lounge", t); s.assertFalse([x for x in t if "killed" in x]); s.P.mem.do("DELETE FROM used WHERE bank='news'"); x = s.P.champagne(); s.assertTrue(all("NPR" == q["name"] for q in x["sources"]))
    def test_every_live_segment_is_built_from_the_board(s):
        for f in (s.P.closing, s.P.glob, s.P.pump, s.P.line):
            x = f(); s.assertIsNotNone(x, f.__name__); facts = [l for l in x["lines"] if l.get("std") == "fact"]; s.assertTrue(facts); s.assertTrue(x["sources"] and x["sources"][0]["url"])
            for l in x["lines"]:
                if re.search(r"\d", l.get("text", "")) and l["who"] == "barry" and l.get("std") == "satire": s.assertNotRegex(l["text"], r"\d+\.\d+%", "a joke never carries a market number")
    def test_a_segment_dies_when_its_number_changes(s):
        x = s.P.closing(); s.assertIsNotNone(s.P.honest(x)); k = x["fresh"][0][0]; keep = s.b.Q[k]["pts"][:]; s.b.Q[k]["pts"] = keep[:-1] + [(keep[-1][0], keep[-1][1] + .01)]; s.assertIsNone(s.P.honest(x)); s.b.Q[k]["pts"] = keep
    def test_every_script_reads(s):
        d = os.path.join(E.ROOT, "episodes", "shelf"); L = [script.load(os.path.join(d, f)) for f in os.listdir(d)]; s.assertGreater(len(L), 30)
        for x in L:
            if x["kind"] == "poor": s.assertTrue(x["sources"]); s.assertGreaterEqual(sum(l.get("std") == "fact" for l in x["lines"]), 3, x["title"])
            if x["kind"] in ("tour", "weekend", "night"): s.assertFalse([l for l in x["lines"] if l.get("std") == "fact"])
            for l in x["lines"]: s.assertNotRegex(l.get("text", ""), r"(?i)\byou should (?:buy|sell)\b|\bguaranteed return")
    def test_claude_writes_and_is_checked(s):
        writer.SEND[0] = claude([NEW, FINE]); x = s.P.write("poor", "Barings Bank"); s.assertIn("card0", x["panels"])
        def bad(**k): writer.SEND[0] = claude([{**json.loads(json.dumps(NEW)), **k}, FINE]); s.assertRaises(script.Bad, s.P.write, "poor", "Barings Bank")
        L = NEW["lines"]; bad(lines=L + [say("It also lost 412 million dollars in Peru.", "fact")]); bad(lines=L + [say("So go buy gold today. You can't lose.", "satire")]); bad(cards=[{"title": "Barings", "rows": [{"label": "Founded", "value": "1931"}, {"label": "Lost", "value": "£999 million"}]}])
        writer.SEND[0] = claude([NEW, {**FINE, "advice": True, "reason": "x"}]); s.assertRaises(script.Bad, s.P.write, "poor", "Barings Bank"); writer.SEND[0] = claude([{**NEW, "lines": [{**l, "std": "fact"} if l["who"] == "barry" else l for l in L[:1] + L[-1:]] * 2, "cards": []}, FINE]); s.assertRaises(script.Bad, s.P.write, "tour", "the vault")
    def test_questions(s):
        sub = lambda t, who: E.room.submit(who, "JaneDoe1987", t)[0]; s.assertEqual(sub("!ask should I buy Bitcoin?", "a"), "ready"); s.assertEqual(sub("!ask what is inflation?", "b"), "ready"); E.PULSE["at"] = time.time(); s.P.answer_plain(); s.P.answer_plain(); Q = [q["seg"] for q in E.QUEUE if q["seg"]["kind"] == "ask"]; t = [" ".join(l.get("text", "") for l in x["lines"]) for x in Q]; s.assertEqual(len(t), 2); s.assertTrue(any("license" in x or "salesman" in x for x in t)); s.assertTrue(any("basket" in x for x in t), t); E.PULSE["at"] = 0
    def test_when_every_source_is_down(s):
        Q, N, F = s.b.Q, s.b.news, s.b.filings; s.b.Q, s.b.news, s.b.filings = {}, [], {}
        try: B = s.P.block(E.Shelf()); s.assertGreater(sum(map(E.length, [b for b in B if b])), 15 * 60, "the shelf carries the show"); s.assertEqual(s.P.ticker()["groups"], []); s.assertTrue(s.P.warn())
        finally: s.b.Q, s.b.news, s.b.filings = Q, N, F
    def test_a_day_on_air(s):
        E.QUEUE.clear(); E.NOW.update(air=None); real = time.time; clock = [real()]; time.time = lambda: clock[0]; seen, air = [], ""
        try:
            clock[0] = PR.ny(clock[0]).replace(hour=10, minute=25).timestamp()                   # 7:25 in the morning and 5:25 in the evening, in Los Angeles
            while PR.ny(clock[0]).weekday() > 3: clock[0] += 86400
            for slot in (0, 10 * 3600):
                clock[0] += slot; t = 0
                while t < 25 * 60: E.PULSE["at"] = clock[0]; q = E.after(air); E.give(q); d = E.length(q["seg"]); E.aired(q["air"]); air = q["air"]; seen.append((q["seg"]["kind"], q["seg"]["id"])); clock[0] += d; t += d
        finally: time.time = real; E.PULSE["at"] = 0
        feat = [i for k, i in seen if k in E.P.FEATURES]; print(f"\n2 slots: {[k for k, _ in seen]}"); s.assertGreaterEqual(len(set(feat)), len(feat) * .7); s.assertIn("closing", [k for k, _ in seen]); s.assertNotIn("weekend", [k for k, _ in seen]); s.assertNotIn("night", [k for k, _ in seen[:20]]); s.assertEqual(seen[0][0], "opening")
if __name__ == "__main__": unittest.main()
