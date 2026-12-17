# Where Barry gets his numbers

Checked on December 17, 2026. Licences change, so look again before adding anything.

| What | Source | Cost | How old is too old |
|---|---|---|---|
| Treasury yields | US Treasury | Free | see `WHAT` in `show/markets.py` |
| Currencies | European Central Bank reference rates, worked out against the dollar | Free, with credit | same |
| Oil, natural gas, gasoline | US Energy Information Administration, through FRED | Free | same |
| Inflation, unemployment, the Fed's target | Bureau of Labor Statistics and the Federal Reserve, through FRED | Free | same |
| National debt | US Treasury, Fiscal Data | Free | same |
| Company results | the company's own filing, SEC EDGAR | Free | filings for a quarter that ended over 220 days ago aren't used |
| Headlines | NPR, Deutsche Welle, the Federal Reserve, the SEC and the European Central Bank. Only the headline is shown, with its source | Free | today's |
| Crypto | CoinMarketCap, free Basic plan. Needs `CMC_KEY` | Free | same |
| Stocks and funds | Twelve Data, Venture plan. Needs `TWELVEDATA_KEY` | $149 a month, or about $124 a month paid yearly | same |

## Before you buy the stock plan

Free stock price feeds are for personal use, and putting them on a public stream breaks their terms. Twelve Data's Venture plan is the cheapest one we found that allows showing prices to the public. Ask them in writing that a live YouTube stream is covered before you pay.

CoinMarketCap's own pages don't completely agree with each other about the free plan and commercial use. If the channel starts earning money, ask them too.

## What was turned down

- CoinGecko's free plan doesn't allow commercial use.
- Coinbase doesn't allow its prices to be displayed publicly.
- Yahoo Finance and Google Finance don't offer a feed for this.

## The website

`.github/workflows/numbers.yml` collects the official numbers each weekday evening and puts them in `site/market.json`. It uses no keys, and it leaves out stocks and crypto, because those licences don't cover a website.
