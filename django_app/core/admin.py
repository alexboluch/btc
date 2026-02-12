from django.contrib import admin
from .models import Provider, Block


@admin.register(Provider)
class ProviderAdmin(admin.ModelAdmin):
    list_display = ('name', 'api_key')


@admin.register(Block)
class BlockAdmin(admin.ModelAdmin):
    list_filter = ('provider__currency', 'saved_at')
    list_display = ('block_number', 'currency', 'provider', 'saved_at')