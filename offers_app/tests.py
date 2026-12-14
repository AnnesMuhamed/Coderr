from django.contrib.auth.models import User
from django.urls import reverse
from rest_framework import status
from rest_framework.authtoken.models import Token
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


def authenticate(client, user):
    """Create a token for the user and adds it to the client."""
    token = Token.objects.create(user=user)
    client.credentials(HTTP_AUTHORIZATION='Token ' + token.key)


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


class OfferCreateTests(APITestCase):

    def setUp(self):
        self.business_user = create_user_with_profile('kevin', 'business')
        self.customer_user = create_user_with_profile('sarah', 'customer')
        self.url = reverse('offer-list')
        self.offer_data = {
            'title': 'Logo Design',
            'description': 'Professional logos for your company.',
            'details': get_details_data(),
        }

    def test_business_user_can_create_offer(self):
        authenticate(self.client, self.business_user)
        response = self.client.post(self.url, self.offer_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Offer.objects.count(), 1)
        self.assertEqual(len(response.data['details']), 3)

    def test_customer_user_cannot_create_offer(self):
        authenticate(self.client, self.customer_user)
        response = self.client.post(self.url, self.offer_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_create_offer_whithout_token(self):
        response = self.client.post(self.url, self.offer_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_create_offer_with_two_details(self):
        authenticate(self.client, self.business_user)
        self.offer_data['details'].pop()
        response = self.client.post(self.url, self.offer_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class OfferFilterTests(APITestCase):

    def setUp(self):
        self.business_user = create_user_with_profile('kevin', 'business')
        self.other_user = create_user_with_profile('lisa', 'business')
        create_offer(self.business_user, 'Logo Design')
        create_offer(self.other_user, 'Website Design')
        self.url = reverse('offer-list')

    def test_filter_by_creator_id(self):
        params = {'creator_id': self.business_user.id}
        response = self.client.get(self.url, params)
        self.assertEqual(response.data['count'], 1)

    def test_filter_by_min_price(self):
        response = self.client.get(self.url, {'min_price': 150})
        self.assertEqual(response.data['count'], 0)

    def test_filter_by_max_delivery(self):
        response = self.client.get(self.url, {'max_delivery_time': 2})
        self.assertEqual(response.data['count'], 0)

    def test_search_by_title(self):
        response = self.client.get(self.url, {'search': 'Logo'})
        self.assertEqual(response.data['count'], 1)

    def test_invalid_query_param(self):
        response = self.client.get(self.url, {'min_price': 'abc'})
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class OfferDetailTests(APITestCase):

    def setUp(self):
        self.business_user = create_user_with_profile('kevin', 'business')
        self.other_user = create_user_with_profile('lisa', 'business')
        self.offer = create_offer(self.business_user)
        self.url = reverse('offer-detail', kwargs={'pk': self.offer.id})

    def test_get_offer_without_token(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_owner_can_update_title(self):
        authenticate(self.client, self.business_user)
        data = {'title': 'New Title'}
        response = self.client.patch(self.url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['title'], 'New Title')

    def test_owner_can_update_package_price(self):
        authenticate(self.client, self.business_user)
        data = {'details': [{'offer_type': 'basic', 'price': 150}]}
        self.client.patch(self.url, data, format='json')
        basic = self.offer.details.get(offer_type='basic')
        self.assertEqual(basic.price, 150)

    def test_other_user_cannot_update_offer(self):
        authenticate(self.client, self.other_user)
        data = {'title': 'New Title'}
        response = self.client.patch(self.url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_owner_can_delete_offer(self):
        authenticate(self.client, self.business_user)
        response = self.client.delete(self.url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Offer.objects.count(), 0)

    def test_other_user_cannot_delete_offer(self):
        authenticate(self.client, self.other_user)
        response = self.client.delete(self.url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)


class OfferPackageTests(APITestCase):

    def setUp(self):
        self.business_user = create_user_with_profile('kevin', 'business')
        offer = create_offer(self.business_user)
        self.package = offer.details.get(offer_type='basic')
        self.url = reverse(
            'offerdetail-detail', kwargs={'pk': self.package.id}
        )

    def test_get_package_with_token(self):
        authenticate(self.client, self.business_user)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['price'], 100)

    def test_get_package_without_token(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
