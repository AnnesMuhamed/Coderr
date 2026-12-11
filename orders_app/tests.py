from django.contrib.auth.models import User
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from offers_app.tests import (
    authenticate,
    create_offer,
    create_user_with_profile,
)
from orders_app.models import Order


def create_order(customer_user, business_user, order_status='in_progress'):
    """Creates an order directly in the database and returns it."""
    return Order.objects.create(
        customer_user=customer_user,
        business_user=business_user,
        title='Basic',
        revisions=1,
        delivery_time_in_days=7,
        price=100,
        features=['Logo'],
        offer_type='basic',
        status=order_status,
    )


class OrderCreateTests(APITestCase):

    def setUp(self):
        self.business_user = create_user_with_profile('kevin', 'business')
        self.customer_user = create_user_with_profile('sarah', 'customer')
        offer = create_offer(self.business_user)
        detail = offer.details.get(offer_type='basic')
        self.data = {'offer_detail_id': detail.id}
        self.url = reverse('order-list')

    def test_customer_can_create_order(self):
        authenticate(self.client, self.customer_user)
        response = self.client.post(self.url, self.data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['business_user'], self.business_user.id)
        self.assertEqual(response.data['status'], 'in_progress')

    def test_business_user_cannot_create_order(self):
        authenticate(self.client, self.business_user)
        response = self.client.post(self.url, self.data, format='json')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_create_order_without_token(self):
        response = self.client.post(self.url, self.data, format='json')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_create_order_with_unknow_package(self):
        authenticate(self.client, self.customer_user)
        data = {'offer_detail_id': 999}
        response = self.client.post(self.url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_create_order_without_package(self):
        authenticate(self.client, self.customer_user)
        response = self.client.post(self.url, {}, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
