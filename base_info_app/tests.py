from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from offers_app.tests import create_offer, create_user_with_profile
from reviews_app.tests import create_review


class BaseInfoTests(APITestCase):

    def setUp(self):
        self.url = reverse('base-info')

    def test_base_info_without_data(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['average_rating'], 0)

    def test_base_info_counts_and_average(self):
        business_user = create_user_with_profile('kevin', 'business')
        customer_user = create_user_with_profile('sarah', 'customer')
        other_customer = create_user_with_profile('tom', 'customer')
        create_offer(business_user)
        create_review(customer_user, business_user, 4)
        create_review(other_customer, business_user, 5)
        response = self.client.get(self.url)
        self.assertEqual(response.data['review_count'], 2)
        self.assertEqual(response.data['average_rating'], 4.5)
        self.assertEqual(response.data['business_profile_count'], 1)
        self.assertEqual(response.data['offer_count'], 1)
