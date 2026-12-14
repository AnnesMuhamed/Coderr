from django.contrib.auth.models import User
from django.urls import reverse
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.test import APITestCase

from auth_app.models import UserProfile


def create_user_with_profile(username, profile_type):
    """Creates a user with a profile of the given type."""
    user = User.objects.create_user(username=username, password='testpass')
    UserProfile.objects.create(user=user, type=profile_type)
    return user


class RegistrationTests(APITestCase):
    """Tests for the registration endpoint."""

    def setUp(self):
        """Prepares the URL and valid registration data."""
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
        self.user = User.objects.create_user(
            username='testuser', password='testpassword'
        )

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


class ProfileTests(APITestCase):
    """Tests for the profile endpoints."""

    def setUp(self):
        """Creates a business and a customer user and logs in the first."""
        self.business = create_user_with_profile('kevin', 'business')
        self.customer = create_user_with_profile('sarah', 'customer')
        token = Token.objects.create(user=self.business)
        self.client.credentials(HTTP_AUTHORIZATION='Token ' + token.key)

    def test_get_own_profile(self):
        """A logged in user can read a profile."""
        url = reverse('profile-detail', kwargs={'user': self.business.id})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['type'], 'business')

    def test_get_profile_without_token(self):
        """Without a token the profile is not shown."""
        self.client.credentials()
        url = reverse('profile-detail', kwargs={'user': self.business.id})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_get_unknown_profile(self):
        """An unknown user id returns 404."""
        url = reverse('profile-detail', kwargs={'user': 999})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_update_own_profile(self):
        """The owner can change his profile."""
        url = reverse('profile-detail', kwargs={'user': self.business.id})
        data = {'first_name': 'Kevin', 'location': 'Berlin'}
        response = self.client.patch(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['first_name'], 'Kevin')
        self.assertEqual(response.data['location'], 'Berlin')

    def test_update_other_profile(self):
        """A user cannot change the profile of someone else."""
        url = reverse('profile-detail', kwargs={'user': self.customer.id})
        data = {'first_name': 'Hacker'}
        response = self.client.patch(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_business_list_contains_only_business(self):
        """The business list only shows business profiles."""
        response = self.client.get(reverse('business-profiles'))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['type'], 'business')

    def test_customer_list_contains_only_customers(self):
        """The customer list only shows customer profiles."""
        response = self.client.get(reverse('customer-profiles'))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data[0]['username'], 'sarah')
