from django.shortcuts import get_object_or_404
from rest_framework import serializers

from offers_app.models import OfferDetail
from orders_app.models import Order


class OrderSerializer(serializers.ModelSerializer):
    """Shows an order and lets the business user change its status."""
    class Meta:
        model = Order
        fields = [
            'id', 'customer_user', 'business_user', 'title', 'revisions',
            'delivery_time_in_days', 'price', 'features', 'offer_type',
            'status', 'created_at', 'updated_at',
        ]
        read_only_fields = [
            'id', 'customer_user', 'business_user', 'title', 'revisions',
            'delivery_time_in_days', 'price', 'features', 'offer_type',
            'created_at', 'updated_at',
        ]


    class OrderCreateSerializer(serializers.ModelSerializer):
        """Creates an order from one offer package."""

        offer_detail_id = serializers.CharField(write_only=True)

        class Meta:
            model = Order
            fields = ['offer_detail_id']

        def create(self, validated_data):
            """Copies the package data into a new order"""
            detail_id = self.validated_data['offer_detail_id']
            detail = get_object_or_404(OfferDetail, id=detail_id)
            return Order.objects.create(
                customer_user=validated_data['customer_user'],
                business_user=detail.offer.user,
                title=detail.title,
                revisions=detail.revisions,
                delivery_time_in_days=detail.delivery_time_in_days,
                price=detail.price,
                features=detail.features,
                offer_type=detail.offer_type,
            )