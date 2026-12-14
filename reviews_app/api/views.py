from rest_framework import filters, generics
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import IsAuthenticated

from orders_app.api.permissions import IsCustomerUserOrReadOnly
from reviews_app.api.permissions import IsReviewerOrReadOnly
from reviews_app.api.serializers import ReviewSerializer
from reviews_app.models import Review


class ReviewListCreateView(generics.ListCreateAPIView):
    """Lists reviews and lets customers create reviews."""

    serializer_class = ReviewSerializer
    permission_classes = [IsAuthenticated & IsCustomerUserOrReadOnly]
    filter_backends = [filters.OrderingFilter]
    ordering_fields = ['updated_at', 'rating']

    def get_queryset(self):
        """Returns the review filtered by the query parameters."""
        queryset = Review.objects.all()
        params = self.request.query_params
        try:
            if params.get('business_user_id'):
                business_user_id = int(params['business_user_id'])
                queryset = queryset.filter(business_user_id=business_user_id)
            if params.get('reviewer_id'):
                reviewer_id = int(params['reviewer_id'])
                queryset = queryset.filter(reviewer_id=reviewer_id)
        except ValueError:
            raise ValidationError({'detail': 'Invalid query parameter.'})
        return queryset

    def perform_create(self, serializer):
        """Saves the logged in user as reviewer."""
        serializer.save(reviewer=self.request.user)


class ReviewDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Lets the reviewer update or delete a review."""

    queryset = Review.objects.all()
    serializer_class = ReviewSerializer
    permission_classes = [IsAuthenticated & IsReviewerOrReadOnly]
