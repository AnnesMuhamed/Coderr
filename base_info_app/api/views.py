from django.db.models import Avg
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from auth_app.models import UserProfile
from offers_app.models import Offer
from reviews_app.models import Review


class BaseInfoView(APIView):
    """Returns general statistics about the platform."""

    permission_classes = [AllowAny]

    def get(self, request):
        average = Review.objects.aggregate(Avg('rating'))['rating__avg']
        business_count = UserProfile.objects.filter(type='business').count()
        data = {
            'review_count': Review.objects.count(),
            'average_rating': round(average or 0, 1),
            'business_profile_count': business_count,
            'offer_count': Offer.objects.count(),
        }
        return Response(data)
