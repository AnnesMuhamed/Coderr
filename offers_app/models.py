from django.contrib.auth.models import User
from django.db import models


class Offer(models.Model):
    """Represents an offer of a business user with three packages."""
    user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name='offers'
    )
    title = models.CharField(max_length=200)
    image = models.FileField(upload_to='offer_images/', blank=True, null=True)
    description = models.TextField(blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-updated_at']
        verbose_name = 'Offer'
        verbose_name_plural = 'Offers'

    def __str__(self):
        return self.title


class OfferDetail(models.Model):
    """Represents one package of an offer: basic, standard or premium."""
    OFFER_TYPE_CHOICES = [
        ('basic', 'Basic'),
        ('standard', 'Standard'),
        ('premium', 'Premium'),
    ]

    offer = models.ForeignKey(
        Offer, on_delete=models.CASCADE, related_name='details'
    )
    title = models.CharField(max_length=200)
    revisions = models.IntegerField()
    delivery_time_in_days = models.PositiveIntegerField()
    price = models.FloatField()
    features = models.JSONField(default=list)
    offer_type = models.CharField(max_length=20, choices=OFFER_TYPE_CHOICES)

    class Meta:
        verbose_name = 'Offer detail'
        verbose_name_plural = 'Offer details'

    def __str__(self):
        return f'{self.offer.title} ({self.offer_type})'
