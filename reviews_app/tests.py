from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from offers_app.tests import authenticate, create_user_with_profile
from reviews_app.models import Review


def create_review(reviewer, business_user, rating=4):
    """Creates a review directly in the database and returns it."""
    return Review.objects.create(
        reviewer=reviewer,
        business_user=business_user,
        rating=rating,
        description='Good work.',
    )


class ReviewCreateTests(APITestCase):

    def setUp(self):
        self.business_user = create_user_with_profile('kevin', 'business')
        self.customer_user = create_user_with_profile('sarah', 'customer')
        self.url = reverse('review-list')
        self.data = {
            'business_user': self.business_user.id,
            'rating': 4,
            'description': 'Great work!',
        }

    def test_customer_can_create_review(self):
        authenticate(self.client, self.customer_user)
        response = self.client.post(self.url, self.data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['reviewer'], self.customer_user.id)

    def test_customer_cannot_review_twice(self):
        create_review(self.customer_user, self.business_user)
        authenticate(self.client, self.customer_user)
        response = self.client.post(self.url, self.data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_business_user_cannot_create_review(self):
        authenticate(self.client, self.business_user)
        response = self.client.post(self.url, self.data, format='json')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_create_reiview_without_token(self):
        response = self.client.post(self.url, self.data, format='json')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_create_review_with_invalid_rating(self):
        authenticate(self.client, self.customer_user)
        self.data['rating'] = 6
        response = self.client.post(self.url, self.data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
