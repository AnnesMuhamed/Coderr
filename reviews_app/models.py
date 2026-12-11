from django.contrib.auth.models import User
from django.db import models


class Review(models.Model):
    """Stores the ratting of a customer for a business user."""

    business_user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name='received_reviews'
    )
    reviewer = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name='written_reviews'
    )
    rating = models.PositiveIntegerField()
    description = models.TextField(blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-updated_at']
        verbose_name = 'Review'
        verbose_name_plural = 'Reviews'

    def __str__(self):
        return f'{self.reviewer.username} -> {self.business_user.username}'
