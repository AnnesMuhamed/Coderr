from django.urls import path

from offers_app.api.views import (
    OfferDetailDetailView,
    OfferDetailView,
    OfferListCreativeView,
)


urlpatterns = [
    path('offers/', OfferListCreativeView.as_view(), name='offer-list'),
    path('offers/<int:pk>/', OfferDetailView.as_view(), name='offer-detail'),
    path(
        'offerdetails/<int:pk>/',
        OfferDetailDetailView.as_view(),
        name='offerdetail-detail',
    ),
]
