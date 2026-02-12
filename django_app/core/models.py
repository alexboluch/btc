from django.db import models


class Provider(models.Model):
    name = models.CharField(max_length=100)
    api_key = models.CharField(max_length=255, null=True, blank=True)
    currency = models.CharField(
        max_length=10,
        choices=[
            ('BTC', 'Bitcoin'),
            ('ETH', 'Ethereum')
        ],
        default='BTC'
    )

    class Meta:
        app_label = 'core'
        unique_together = ('api_key', 'currency')


class Block(models.Model):
    provider = models.ForeignKey(Provider, on_delete=models.SET_NULL, null=True)
    block_number = models.BigIntegerField()
    created_at_provider = models.DateTimeField(null=True, blank=True)
    saved_at = models.DateTimeField(auto_now_add=True)

    @property
    def currency(self):
        return self.provider.currency

    def __str__(self):
        return f"{self.currency} - #{self.block_number}"

    class Meta:
        app_label = 'core'
