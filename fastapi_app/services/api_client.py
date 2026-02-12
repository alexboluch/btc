import httpx


class BitcoinClient:
    url = "https://pro-api.coinmarketcap.com/v1/blockchain/statistics/latest"

    def __init__(self, provider_obj):
        self.api_key = provider_obj.api_key
        self.symbol = "BTC"

    async def fetch_block(self):
        headers = {
            'Accepts': 'application/json',
            'X-CMC_PRO_API_KEY': self.api_key,
        }
        params = {'symbol': self.symbol}

        async with httpx.AsyncClient() as client:
            response = await client.get(self.url, headers=headers, params=params, timeout=10.0)
            response.raise_for_status()
            data = response.json()

            coin_data = data['data'][self.symbol]
            return {
                "block_number": coin_data["total_blocks"] - 1,
                "currency": self.symbol,
                "created_at": data['status'].get("timestamp")
            }


class EthereumClient:
    url = "https://api.blockchair.com/ethereum/stats"

    def __init__(self, provider_obj):
        self.api_key = provider_obj.api_key
        self.symbol = "ETH"

    async def fetch_block(self):
        async with httpx.AsyncClient() as client:
            response = await client.get(self.url, timeout=10.0)
            response.raise_for_status()
            data = response.json()
            return {
                "block_number": data["data"]["blocks"] - 1,
                "currency": self.symbol,
                "created_at": None
            }