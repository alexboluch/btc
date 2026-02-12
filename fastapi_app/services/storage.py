from core.models import Block, Provider
from django.utils.dateparse import parse_datetime


async def save_block_to_db(data: dict, provider_name: str):
    try:
        provider = await Provider.objects.filter(name=provider_name).afirst()

        if not provider:
            print(f"Провайдер {provider_name} не знайдений в БД")
            return False

        block, created = await Block.objects.aupdate_or_create(
            block_number=data["block_number"],
            defaults={
                'provider': provider,
                'created_at_provider': parse_datetime(data["created_at"]) if data["created_at"] else None
            }
        )
        action = "Створено" if created else "Оновлено"
        print(f"{action} блок #{block.block_number}")
        return True

    except Exception as e:
        print(f"Помилка збереження в БД: {e}")
        return False