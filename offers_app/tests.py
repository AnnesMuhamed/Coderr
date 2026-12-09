from django.contrib.auth.models import User
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from auth_app.models import UserProfile
from offers_app.models import Offer, OfferDetail


def create_user_with_profile(username, profile_type):
    """Creates a user with a profile and returns the user."""
    user = User.objects.create_user(username=username, password='testpass123')
    UserProfile.objects.create(user=user, type=profile_type)
    return user


def get_details_data():
    """Returns the data for the three packages of an offer."""
    return [
        {'title': 'Basic', 'revisions': 1, 'delivery_time_in_days': 7,
         'price': 100, 'features': ['Logo'], 'offer_type': 'basic'},
        {'title': 'Standard', 'revisions': 3, 'delivery_time_in_days': 5,
         'price': 200, 'features': ['Logo', 'Card'], 'offer_type': 'standard'},
        {'title': 'Premium', 'revisions': 5, 'delivery_time_in_days': 3,
         'price': 500, 'features': ['Logo', 'Card', 'Flyer'],
         'offer_type': 'premium'},
    ]


def create_offer(user, title='Website Design'):
    """Creates an offer with three packages and returns it."""
    offer = Offer.objects.create(user=user, title=title)
    for detail_data in get_details_data():
        OfferDetail.objects.create(offer=offer, **detail_data)
    return offer


class OfferListTest(APITestCase):

    def setUp(self):
        self.business_user = create_user_with_profile('kevin', 'business')
        self.url = reverse('offer-list')

    def test_list_offers_without_token(self):
        create_offer(self.business_user)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['count'], 1)

    def test_list_offers_is_paginated(self):
        for number in range(7):
            create_offer(self.business_user, f'Offer {number}')
        response = self.client.get(self.url)
        self.assertEqual(response.data['count'], 7)
        self.assertEqual(len(response.data['results']), 6)