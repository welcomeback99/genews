"""Turn raw CoinGecko payloads into a dated Genews digest.

Every story cites the exact endpoint values behind it, so a reader can
trace each claim back to the API response it came from.
"""
from datetime import datetime, timezone


def _fmt_usd(value):
    if value is None:
        return "n/a"
    value = float(value)
    if abs(value) >= 1e12:
        return f"${value / 1e12:.2f}T"
    if abs(value) >= 1e9:
        return f"${value / 1e9:.2f}B"
    if abs(value) >= 1e6:
        return f"${value / 1e6:.2f}M"
    if abs(value) >= 1:
        return f"${value:,.2f}"
    return f"${value:.6f}"


def _fmt_pct(value):
    if value is None:
        return "n/a"
    return f"{float(value):+.2f}%"


def _mover_story(coin, direction):
    change = coin.get("price_change_percentage_24h")
    name = coin.get("name", coin.get("id", "Unknown"))
    symbol = (coin.get("symbol") or "").upper()
    verb = "surges" if (change or 0) >= 0 else "slides"
    headline = f"{name} ({symbol}) {verb} {_fmt_pct(change)} in 24h"
    body = (
        f"{name} trades at {_fmt_usd(coin.get('current_price'))} after a "
        f"{_fmt_pct(change)} move over the last 24 hours, with "
        f"{_fmt_usd(coin.get('total_volume'))} in 24h volume and a market cap of "
        f"{_fmt_usd(coin.get('market_cap'))} (rank #{coin.get('market_cap_rank')})."
    )
    return {
        "headline": headline,
        "body": body,
        "kind": direction,
        "citations": [
            {"endpoint": "GET /coins/markets", "field": "price_change_percentage_24h", "value": change},
            {"endpoint": "GET /coins/markets", "field": "current_price", "value": coin.get("current_price")},
            {"endpoint": "GET /coins/markets", "field": "total_volume", "value": coin.get("total_volume")},
            {"endpoint": "GET /coins/markets", "field": "market_cap", "value": coin.get("market_cap")},
        ],
    }


def build_digest(data, now=None):
    """Build the digest dict from a fetch_all()-shaped payload."""
    now = now or datetime.now(timezone.utc)
    markets = [c for c in data.get("markets", []) if c.get("price_change_percentage_24h") is not None]
    gainers = [c for c in sorted(markets, key=lambda c: c["price_change_percentage_24h"], reverse=True) if c["price_change_percentage_24h"] > 0][:3]
    losers = [c for c in sorted(markets, key=lambda c: c["price_change_percentage_24h"]) if c["price_change_percentage_24h"] < 0][:3]

    stories = [_mover_story(c, "gainer") for c in gainers]
    stories += [_mover_story(c, "loser") for c in losers]

    glob = (data.get("global") or {}).get("data", {})
    snapshot = {
        "total_market_cap_usd": (glob.get("total_market_cap") or {}).get("usd"),
        "total_volume_usd": (glob.get("total_volume") or {}).get("usd"),
        "market_cap_change_24h_pct": glob.get("market_cap_change_percentage_24h_usd"),
        "btc_dominance_pct": (glob.get("market_cap_percentage") or {}).get("btc"),
        "eth_dominance_pct": (glob.get("market_cap_percentage") or {}).get("eth"),
        "active_cryptocurrencies": glob.get("active_cryptocurrencies"),
        "citations": [
            {"endpoint": "GET /global", "field": "data.total_market_cap.usd", "value": (glob.get("total_market_cap") or {}).get("usd")},
            {"endpoint": "GET /global", "field": "data.market_cap_change_percentage_24h_usd", "value": glob.get("market_cap_change_percentage_24h_usd")},
        ],
    }

    trending = []
    for entry in (data.get("trending") or {}).get("coins", [])[:7]:
        item = entry.get("item", {})
        trending.append({
            "name": item.get("name"),
            "symbol": (item.get("symbol") or "").upper(),
            "market_cap_rank": item.get("market_cap_rank"),
            "price_usd": (item.get("data") or {}).get("price"),
            "citation": {"endpoint": "GET /search/trending", "field": "coins[].item", "value": item.get("id")},
        })

    wire = []
    for pool in (data.get("new_pools") or {}).get("data", [])[:8]:
        attrs = pool.get("attributes", {})
        wire.append({
            "name": attrs.get("name"),
            "address": attrs.get("address"),
            "created_at": attrs.get("pool_created_at"),
            "reserve_usd": attrs.get("reserve_in_usd"),
            "volume_24h_usd": (attrs.get("volume_usd") or {}).get("h24"),
            "citation": {"endpoint": "GET /onchain/networks/solana/new_pools", "field": "data[].attributes", "value": attrs.get("address")},
        })

    return {
        "title": "Genews — Daily Crypto Digest",
        "date": now.strftime("%Y-%m-%d"),
        "generated_at": now.isoformat(),
        "stories": stories,
        "snapshot": snapshot,
        "trending": trending,
        "new_pools_wire": wire,
        "attribution": "Data provided by CoinGecko (https://www.coingecko.com).",
    }
