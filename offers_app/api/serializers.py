from django.db.models import Min
from rest_framework import serializers

from offers_app.models import Offer, OfferDetail


class OfferDetailSerializer(serializers.ModelSerializer):
    """Serializes all fields of one offer package."""

    class Meta:
        model = OfferDetail
        fields = [
            'id', 'title', 'revisions', 'delivery_time_in_days',
            'price', 'features', 'offer_type',
        ]



class OfferDetailLinkSerializer(serializers.ModelSerializer):
    """Serializes an offer package as id and url."""
    url = serializers.SerializerMethodField()

    class Meta:
        model = OfferDetail
        fields = ['id', 'url']

    def get_url(self, obj):
        """Returns the url of the offer package."""
        return f'/offerdetails/{obj.id}/'


class OfferListSerializer(serializers.ModelSerializer):
    """Serializes an offer with links, lowest price and user details."""
    details = OfferDetailLinkSerializer(many=True, read_only=True)
    min_price = serializers.SerializerMethodField()
    min_delivery_time = serializers.SerializerMethodField()
    user_details = serializers.SerializerMethodField()

    class Meta:
        model = Offer
        fields = [
            'id', 'user', 'title', 'image', 'description', 'created_at',
            'updated_at', 'details', 'min_price', 'min_delivery_time',
            'user_details',
        ]

    def get_min_price(self, obj):
        """Returns the lowest price of all packages."""
        result = obj.details.aggregate(Min('price'))
        return result['price__min']

    def get_min_delivery_time(self, obj):
        """Returns the shortest delivery time of all packages."""
        result = obj.details.aggregate(Min('delivery_time_in_days'))
        return result['delivery_time_in_days__min']

    def get_user_details(self, obj):
        """Returns first name, last name and username of the creator."""
        return {
            'first_name': obj.user.first_name,
            'last_name': obj.user.last_name,
            'username': obj.user.username
        }


class OfferWriteSerializer(serializers.ModelSerializer):
    """Creates and updates an offer together with its packages."""
    details = OfferDetailSerializer(many=True)

    class Meta:
        model = Offer
        fields = [
            'id', 'title', 'image', 'description', 'details'
        ]

    def validate_details(self, value):
        """Ensures three packages on create and an offer type on update."""
        if self.instance is None and len(value) != 3:
            raise serializers.ValidationError(
                'An offer must have exactly 3 details.'
            )
        for detail in value:
            if 'offer_type' not in detail:
                raise serializers.ValidationError(
                    'Each detail needs an offer_type.'
                )
        return value

    def create(self, validated_data):
        """Creates the offer and its three packages."""
        details_data = validated_data.pop('details')
        offer = Offer.objects.create(**validated_data)
        for detail_data in details_data:
            OfferDetail.objects.create(offer=offer, **detail_data)
        return offer

    def update(self, instance, validated_data):
        """Updates the offer and the packages that were sent."""
        details_data = validated_data.pop('details', [])
        for detail_data in details_data:
            self.update_detail(instance, detail_data)
        return super().update(instance, validated_data)

    def update_detail(self, offer, data):
        """Updates the package of the offer with the same offer type."""
        detail = offer.details.get(offer_type=data['offer_type'])
        detail.title = data.get('title', detail.title)
        detail.revisions = data.get('revisions', detail.revisions)
        detail.delivery_time_in_days = data.get(
            'delivery_time_in_days', detail.delivery_time_in_days
        )
        detail.price = data.get('price', detail.price)
        detail.features = data.get('features', detail.features)
        detail.save()
