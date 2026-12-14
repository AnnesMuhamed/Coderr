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


class OrderUpdateTests(APITestCase):

    def setUp(self):
        self.business_user = create_user_with_profile('kevin', 'business')
        self.other_user = create_user_with_profile('lisa', 'business')
        self.customer_user = create_user_with_profile('sarah', 'customer')
        order = create_order(self.customer_user, self.business_user)
        self.list_url = reverse('order-list')
        self.url = reverse('order-detail', kwargs={'pk': order.id})

    def test_customer_sees_own_order(self):
        authenticate(self.client, self.customer_user)
        response = self.client.get(self.list_url)
        self.assertEqual(len(response.data), 1)

    def test_other_user_sees_no_orders(self):
        authenticate(self.client, self.other_user)
        response = self.client.get(self.list_url)
        self.assertEqual(len(response.data), 0)

    def test_business_user_can_update_status(self):
        authenticate(self.client, self.business_user)
        data = {'status': 'completed'}
        response = self.client.patch(self.url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['status'], 'completed')

    def test_customer_cannot_update_status(self):
        authenticate(self.client, self.customer_user)
        data = {'status': 'completed'}
        response = self.client.patch(self.url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_update_with_invalid_status(self):
        authenticate(self.client, self.business_user)
        data = {'status': 'finished'}
        response = self.client.patch(self.url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class OrderDeleteAndCountTests(APITestCase):

    def setUp(self):
        self.business_user = create_user_with_profile('kevin', 'business')
        self.customer_user = create_user_with_profile('sarah', 'customer')
        self.order = create_order(self.customer_user, self.business_user)
        create_order(self.customer_user, self.business_user, 'completed')

    def test_admin_can_delete_order(self):
        admin = User.objects.create_user(
            username='admin', password='restpass123', is_staff=True
        )
        authenticate(self.client, admin)
        url = reverse('order-detail', kwargs={'pk': self.order.id})
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

    def test_business_user_cannot_delete_order(self):
        authenticate(self.client, self.business_user)
        url = reverse('order-detail', kwargs={'pk': self.order.id})
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_order_count(self):
        authenticate(self.client, self.customer_user)
        kwargs = {'business_user_id': self.business_user.id}
        response = self.client.get(reverse('order-count', kwargs=kwargs))
        self.assertEqual(response.data['order_count'], 1)

    def test_completed_order_count(self):
        authenticate(self.client, self.customer_user)
        kwargs = {'business_user_id': self.business_user.id}
        url = reverse('completed-order-count', kwargs=kwargs)
        response = self.client.get(url)
        self.assertEqual(response.data['completed_order_count'], 1)

    def test_order_count_for_unknown_business_user(self):
        authenticate(self.client, self.customer_user)
        kwargs = {'business_user_id': self.customer_user.id}
        response = self.client.get(reverse('order-count', kwargs=kwargs))
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
