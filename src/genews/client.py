"""CoinGecko API client for Genews (stdlib only).

Live mode reads the API key from the COINGECKO_API_KEY environment variable
only. The key is never printed, logged, or stored.
"""
import json
import os
import urllib.request

BASE_URL = "https://api.coingecko.com/api/v3"


class CoinGeckoClient:
    """Minimal read-only client for the endpoints Genews uses."""

    def __init__(self, api_key=None, base_url=BASE_URL, timeout=30):
        self.api_key = api_key if api_key is not None else os.environ.get("COINGECKO_API_KEY", "")
        self.base_url = base_url
        self.timeout = timeout

    def _get(self, path, params=None):
        url = self.base_url + path
        if params:
            query = "&".join(f"{k}={v}" for k, v in params.items())
            url = f"{url}?{query}"
        headers = {"accept": "application/json", "user-agent": "genews/1.0"}
        if self.api_key:
            headers["x-cg-demo-api-key"] = self.api_key
        request = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(request, timeout=self.timeout) as response:
            return json.loads(response.read().decode("utf-8"))

    def trending(self):
        """GET /search/trending — most searched coins in the last 24h."""
        return self._get("/search/trending")

    def global_stats(self):
        """GET /global — total market cap, volume, dominance."""
        return self._get("/global")

    def markets(self, per_page=50):
        """GET /coins/markets — top coins with 24h price change."""
        return self._get(
            "/coins/markets",
            {
                "vs_currency": "usd",
                "order": "market_cap_desc",
                "per_page": per_page,
                "page": 1,
                "price_change_percentage": "24h",
            },
        )

    def new_solana_pools(self, page=1):
        """GET /onchain/networks/solana/new_pools — newest Solana pools."""
        return self._get("/onchain/networks/solana/new_pools", {"page": page})

    def fetch_all(self):
        """Fetch every section Genews needs, in one dict."""
        return {
            "trending": self.trending(),
            "global": self.global_stats(),
            "markets": self.markets(),
            "new_pools": self.new_solana_pools(),
        }
