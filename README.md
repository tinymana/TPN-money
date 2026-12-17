# Goldberg's Billions

A 24/7 financial comedy show for [The Puppet Network](https://www.thepuppet.network). Real money news, real numbers, and Billion Barry Goldberg, a puppet who's read some of it.

Making sense of money. Mostly mine.

**It's entertainment. It isn't financial advice.** Barry's a puppet, he isn't based on anybody real, and he never tells anybody to buy or sell anything.

## Put it on the streaming PC

The TPN Control Center installs it by itself when the network's schedule says it's ready. To do it by hand, in PowerShell:

    irm https://raw.githubusercontent.com/tinymana/TPN-money/main/install.ps1 | iex

It shares the voices Your Weather Live already installed. Run it again any time to update. Your settings, keys and recordings are kept.

| What | Address |
|---|---|
| Dashboard | http://127.0.0.1:8016/ |
| OBS browser source, 1920 x 1080, with "Control audio via OBS" on | http://127.0.0.1:8016/studio/?obs |

## What's on it

| Segment | What it is |
|---|---|
| The Closing Bell | the latest official numbers, with a bell |
| Global Money | what a dollar's worth around the world |
| Barry's Big Bets | a company worth watching, straight from its own SEC filing |
| Champagne Problems | real business headlines, each one credited |
| What Things Cost | gas, prices, jobs and the national debt, guessed at by a man who's never bought gas |
| Poor Decisions | 11 real financial disasters, with sources |
| Barry Explains | 10 plain-English explainers, with the sums checked |
| The penthouse, the weekend and the small hours | pure comedy. The weekend ones only run at weekends, and the night ones only at night |

New disasters and explainers are written in the Claude app and arrive with updates. The Claude key is only for answering viewers, with Haiku, for at most 25 cents a day. They ask him things with `!ask` in the YouTube chat.

## Where the numbers come from

Interest rates, currencies, oil, gas, inflation, jobs, the debt and company filings come from official sources. They're free, they need no key, and they're on as soon as the show starts.

Two things are off until you decide about them. Neither one is needed, and the ticker simply leaves them out.

- **Crypto prices** need a free CoinMarketCap key.
- **Stock prices** need a paid Twelve Data plan. Nobody gives away the right to show live stock prices to the public.

Both go in the `.env` file. [docs/DATA_SOURCES.md](docs/DATA_SOURCES.md) has the details.

## The rules it never breaks

- Every market number on screen came from a source, shows its date, and comes off by itself when it's too old.
- A number that moved further than it could have is refused.
- Facts and jokes are separate lines. A label on screen says which one you're hearing.
- The program builds the market segments from the numbers. Claude never writes those, so there's nothing for it to get wrong.

[docs/HOW_IT_WORKS.md](docs/HOW_IT_WORKS.md) explains the rest.

`START_DEMO.bat` on Windows or `./start_demo.sh` runs the whole channel with captions, no voices and made-up numbers. It says SAMPLE on screen the whole time.

    npm install && npm run build      after changing anything in studio/src
    npm test                          no internet needed
    python tools/site.py              after changing a script, to update the website
