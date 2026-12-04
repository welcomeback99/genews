# Genews — Daily Crypto Digest

Genews turns CoinGecko market and onchain data into a readable daily crypto
news digest. Each edition leads with headline stories for the day's biggest
movers, followed by a market snapshot, a trending list, and a wire of the
newest Solana pools. Every story cites the exact endpoint values behind it,
so each claim can be traced back to the API response it came from.

Output editions: a self-contained HTML news page, a Markdown edition, and a
JSON edition for downstream tools.

## Setup

Genews is pure Python 3 standard library — no packages to install.

```bash
git clone <repo-url>
cd genews
cp .env.example .env   # then put your CoinGecko key in .env (optional for fixture mode)
```

Run the offline demo (no key needed):

```bash
python3 src/genews/cli.py --fixture fixtures/sample.json --out out/
```

Run live against CoinGecko:

```bash
export COINGECKO_API_KEY=<your key>
python3 src/genews/cli.py --live --out out/
```

Each run writes `genews-YYYY-MM-DD.html`, `.md`, and `.json` into the output
directory. Open the HTML file in any browser to read the edition.

Run the tests:

```bash
python3 -m unittest discover -s tests -v
```

## How CoinGecko API is used

Genews is built on four CoinGecko endpoints; the API is the sole data source:

- `GET /coins/markets` — top coins with 24h price change; the biggest
  gainers and losers become the headline stories.
- `GET /global` — total market cap, 24h market-cap change, BTC/ETH
  dominance, and active cryptocurrency count for the market snapshot.
- `GET /search/trending` — the most searched coins of the last 24h for the
  trending section.
- `GET /onchain/networks/solana/new_pools` — the newest Solana liquidity
  pools for the new-pools wire.

Stories cite endpoint, field, and value (for example
`GET /coins/markets · price_change_percentage_24h = -10.63`), making the
digest auditable against the raw API responses.

## How Solana is used

Solana is the onchain beat of the digest: Genews watches newly created
Solana liquidity pools through CoinGecko's onchain data and reports them in
the "New Solana pools wire" with pool name, reserve, 24h volume, creation
time, and pool address — a news wire for fresh Solana market activity.

## Demo

- Demo video (84 seconds): `demo/genews-demo.mp4`
- Screenshots of a generated edition: `screenshots/01-headline-story.png`,
  `screenshots/02-market-snapshot.png`, `screenshots/03-solana-pools-wire.png`
- Real-data edition from a live CoinGecko snapshot captured 2026-12-04:
  `examples/live-2026-12-04.html` / `.md` / `.json`, reproducible offline
  with `python3 src/genews/cli.py --fixture fixtures/live-2026-12-04.json --out out/`

## Attribution

Data provided by CoinGecko — https://www.coingecko.com. Genews is an
independent project and is not affiliated with CoinGecko.

## New-build statement

Genews was built fresh during the CoinGecko Long Tail build window
(1–15 December 2026) for the "Analytics, Data & Media with Coingecko Data"
track. It is new code written for this hackathon.
