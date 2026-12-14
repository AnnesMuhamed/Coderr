from rest_framework import serializers

from reviews_app.models import Review


class ReviewSerializer(serializers.ModelSerializer):
    """Shows, creates and updates reviews."""

    class Meta:
        model = Review
        fields = [
            'id', 'business_user', 'reviewer', 'rating', 'description',
            'created_at', 'updated_at',
        ]
        read_only_fields = ['reviewer', 'created_at', 'updated_at']

    def validate_rating(self, value):
        """Ensures that the rating is between 1 and 5"""
        if value < 1 or value > 5:
            raise serializers.ValidationError(
                'Rating must be between 1 and 5.'
            )
        return value

    def validate(self, attrs):
        """Ensures that a customer reviews a business user only once."""
        if self.instance is None:
            reviewer = self.context['request'].user
            reviews = Review.objects.filter(
                reviewer=reviewer, business_user=attrs['business_user']
            )
            if reviews.exists():
                raise serializers.ValidationError(
                    {'detail': 'You have already reviewed this user.'}
                )
        return attrs

    def update(self, instance, validated_data):
        """"Updates only rating and description."""
        validated_data.pop('business_user', None)
        return super().update(instance, validated_data)
