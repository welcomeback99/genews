"""Render a Genews digest as HTML, Markdown, and JSON editions."""
import html
import json


def _esc(value):
    return html.escape("" if value is None else str(value))


def _cite_text(citations):
    parts = []
    for c in citations:
        parts.append(f"{c['endpoint']} · {c['field']} = {c['value']}")
    return "; ".join(parts)


def render_markdown(digest):
    lines = [f"# {digest['title']}", f"_{digest['date']} · generated {digest['generated_at']}_", ""]
    lines.append("## Top stories")
    for story in digest["stories"]:
        lines.append(f"### {story['headline']}")
        lines.append(story["body"])
        lines.append(f"_Source: {_cite_text(story['citations'])}_")
        lines.append("")
    snap = digest["snapshot"]
    lines.append("## Market snapshot")
    lines.append(f"- Total market cap: {snap['total_market_cap_usd']}")
    lines.append(f"- 24h change: {snap['market_cap_change_24h_pct']}%")
    lines.append(f"- BTC dominance: {snap['btc_dominance_pct']}% · ETH dominance: {snap['eth_dominance_pct']}%")
    lines.append(f"- Active cryptocurrencies: {snap['active_cryptocurrencies']}")
    lines.append(f"_Source: {_cite_text(snap['citations'])}_")
    lines.append("")
    lines.append("## Trending now")
    for t in digest["trending"]:
        lines.append(f"- {t['name']} ({t['symbol']}) — rank #{t['market_cap_rank']}, {t['price_usd']}")
    lines.append("")
    lines.append("## New Solana pools wire")
    for p in digest["new_pools_wire"]:
        lines.append(f"- {p['name']} — reserve {p['reserve_usd']}, created {p['created_at']} ({p['address']})")
    lines.append("")
    lines.append(f"_{digest['attribution']}_")
    return "\n".join(lines) + "\n"


def render_html(digest):
    stories = []
    for story in digest["stories"]:
        stories.append(
            f'<article class="story {story["kind"]}"><h3>{_esc(story["headline"])}</h3>'
            f"<p>{_esc(story['body'])}</p>"
            f'<p class="source">Source: {_esc(_cite_text(story["citations"]))}</p></article>'
        )
    snap = digest["snapshot"]
    trending = "".join(
        f"<li>{_esc(t['name'])} ({_esc(t['symbol'])}) — rank #{_esc(t['market_cap_rank'])}</li>"
        for t in digest["trending"]
    )
    wire = "".join(
        f"<li>{_esc(p['name'])} — reserve {_esc(p['reserve_usd'])}, created {_esc(p['created_at'])}</li>"
        for p in digest["new_pools_wire"]
    )
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>{_esc(digest['title'])} — {_esc(digest['date'])}</title>
<style>body{{font-family:Georgia,serif;max-width:760px;margin:2rem auto;padding:0 1rem;color:#1a1a1a}}
h1{{border-bottom:3px double #333;padding-bottom:.3rem}} .story{{margin:1.2rem 0}}
.source{{font-size:.8rem;color:#666}} .snapshot{{background:#f4f1ea;padding:1rem}}</style></head>
<body><h1>{_esc(digest['title'])}</h1><p>{_esc(digest['date'])}</p>
<h2>Top stories</h2>{''.join(stories)}
<section class="snapshot"><h2>Market snapshot</h2>
<p>Total market cap: {_esc(snap['total_market_cap_usd'])} · 24h change: {_esc(snap['market_cap_change_24h_pct'])}% ·
BTC dominance: {_esc(snap['btc_dominance_pct'])}% · ETH dominance: {_esc(snap['eth_dominance_pct'])}%</p>
<p class="source">Source: {_esc(_cite_text(snap['citations']))}</p></section>
<h2>Trending now</h2><ul>{trending}</ul>
<h2>New Solana pools wire</h2><ul>{wire}</ul>
<footer><p>{_esc(digest['attribution'])}</p></footer></body></html>
"""


def render_json(digest):
    return json.dumps(digest, indent=2) + "\n"
