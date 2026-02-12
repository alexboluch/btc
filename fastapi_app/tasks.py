from core.models import Provider
from services.api_client import BitcoinClient, EthereumClient
from services.storage import save_block_to_db


async def sync_btc_task():
    providers = [p async for p in Provider.objects.filter(currency="BTC")]
    for provider_obj in providers:
        try:
            client = BitcoinClient(provider_obj)
            data = await client.fetch_block()
            await save_block_to_db(data, provider_name=provider_obj.name)
            print(f"BTC get from {provider_obj.name}")
            break
        except Exception as e:
            print(f"Error from {provider_obj.name}: {e}")
            continue


async def sync_eth_task():
    provider_obj = await Provider.objects.filter(currency="ETH").afirst()
    if provider_obj:
        try:
            client = EthereumClient(provider_obj)
            data = await client.fetch_block()
            await save_block_to_db(data, provider_name=provider_obj.name)
        except Exception as e:
            print(f"Error ETH: {e}")
