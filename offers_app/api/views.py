from django.db.models import Min
from rest_framework import filters, generics
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import IsAuthenticated

from offers_app.api.pagination import OfferPagination
from offers_app.api.permissions import (
    IsBusinessUserOrReadOnly,
    IsOfferOwnerOrReadOnly,
)
from offers_app.api.serializers import OfferDetailSerializer, OfferListSerializer, OfferWriteSerializer
from offers_app.models import Offer, OfferDetail


class OfferListCreativeView(generics.ListCreateAPIView):
    """Lists offers with filters and lets business users create offers."""
    permission_classes = [IsBusinessUserOrReadOnly]
    pagination_class = OfferPagination
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['title', 'description']
    ordering_fields = ['updated_at', 'min_price']

    def get_queryset(self):
        """Returns all offers with their lowest price and delivery time."""
        queryset = Offer.objects.annotate(
            min_price=Min('details__price'),
            min_delivery_time=Min('details__delivery_time_in_days')
        ).order_by('-updated_at')
        return self.filter_by_params(queryset)

    def filter_by_params(self, queryset):
        """Filters the offers by creator, price and delivery time."""
        params = self.request.query_params
        try:
            if params.get('creator_id'):
                queryset = queryset.filter(user_id=int(params['creator_id']))
            if params.get('min_price'):
                min_price = float(params['min_price'])
                queryset = queryset.filter(min_price__gte=min_price)
            if params.get('max_delivery_time'):
                max_days = int(params['max_delivery_time'])
                queryset = queryset.filter(min_delivery_time__lte=max_days)
        except ValueError:
            raise ValidationError({'detail': 'Invalid query parameter.'})
        return queryset

    def get_serializer_class(self):
        """Returns the write serializer for POST, else the list serializer."""
        if self.request.method == 'POST':
            return OfferWriteSerializer
        return OfferListSerializer

    def perform_create(self, serializer):
        """Saves the new offer with the current user as creator."""
        serializer.save(user=self.request.user)


class OfferDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Shows, updates or deletes a single offer."""
    queryset = Offer.objects.all()
    permission_classes = [IsAuthenticated & IsOfferOwnerOrReadOnly]

    def get_serializer_class(self):
        """Returns the write serializer for PATCH, else the list serializer."""
        if self.request.method == 'PATCH':
            return OfferWriteSerializer
        return OfferListSerializer


class OfferDetailDetailView(generics.RetrieveAPIView):
    """Shows a single offer package."""
    queryset = OfferDetail.objects.all()
    serializer_class = OfferDetailSerializer
