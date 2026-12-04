# Genews demo script (≤3 minutes)

1. **Hook (0:00–0:20)** — "Crypto data is everywhere; readable news is not.
   Genews turns CoinGecko data into a daily digest anyone can read."
2. **Live run (0:20–0:50)** — Terminal: `python3 src/genews/cli.py --live --out out/`.
   Show the one-line summary (stories / trending / new pools).
3. **The edition (0:50–1:40)** — Open the generated HTML page. Walk the top
   story, point at the source citation under it (endpoint + field + value),
   then the market snapshot and trending list.
4. **Solana wire (1:40–2:10)** — Scroll to the new Solana pools wire; note
   reserve, creation time, and pool address straight from onchain data.
5. **Editions (2:10–2:40)** — Show the Markdown and JSON editions of the same
   digest; mention fixture mode for offline runs and the test suite.
6. **Close (2:40–3:00)** — Recap: four CoinGecko endpoints, auditable
   citations, three editions, zero dependencies.
