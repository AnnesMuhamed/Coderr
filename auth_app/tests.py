from django.contrib.auth.models import User
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from auth_app.models import UserProfile


class RegistrationTests(APITestCase):
    """Tests for the URL and valid registration data."""
    def setUp(self):
        self.url = reverse('registration')
        self.data = {
            'username': 'testuser',
            'email': 'test@mail.de',
            'password': 'testpassword',
            'repeated_password': 'testpassword',
            'type': 'customer',
        }

    def test_registration_create_user_and_profile(self):
        """Valid data creates a user with a customer profile."""
        response = self.client.post(self.url, self.data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn('token', response.data)
        profile = UserProfile.objects.get(user__username='testuser')
        self.assertEqual(profile.type, 'customer')

    def test_registration_with_different_passwords(self):
        """Different passwords are rejected."""
        self.data['repeated_password'] = 'otherpassword'
        response = self.client.post(self.url, self.data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_registration_with_invalid_type(self):
        """An unknown account type is rejected."""
        self.data['type'] = 'admin'
        response = self.client.post(self.url, self.data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class LoginTests(APITestCase):
    """Tests for the login endpoint."""

    def setUp(self):
        """Creates a user to log in with."""
        self.url = reverse('login')
        self.user = User.objects.create_user(username='testuser', password='testpassword')

    def test_login_with_valid_data(self):
        """Correct username and password return a token."""
        data = {'username': 'testuser', 'password': 'testpassword'}
        response = self.client.post(self.url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['user_id'], self.user.id)

    def test_login_with_wrong_password(self):
        """A wrong password is rejected."""
        data = {'username': 'testuser', 'password': 'wrong'}
        response = self.client.post(self.url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
