from rest_framework import generics, status
from rest_framework.authtoken.models import Token
from rest_framework.authtoken.views import ObtainAuthToken
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from auth_app.api.permissions import IsProfileOwnerOrReadOnly
from auth_app.api.serializers import (
    BusinessProfileSerializer,
    CustomerProfileSerializer,
    ProfileSerializer,
    RegistrationSerializer,
)
from auth_app.models import UserProfile


def get_auth_data(user):
    """Return the token and the user details for the auth response."""
    token, created = Token.objects.get_or_create(user=user)
    return {
        'token': token.key,
        'username': user.username,
        'email': user.email,
        'user_id': user.id,
    }


class RegistrationView(APIView):
    """Registers a new user and returns the auth token and user details."""
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RegistrationSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            return Response(
                get_auth_data(user),
                status=status.HTTP_201_CREATED
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class LoginView(ObtainAuthToken):
    """Logs a user in and returns the token with user details."""
    permission_classes = [AllowAny]

    def post(self, request):
        """Checks username and password and returns the user details."""
        serializer = self.serializer_class(data=request.data)
        if serializer.is_valid():
            user = serializer.validated_data['user']
            return Response(get_auth_data(user), status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class ProfileDetailView(generics.RetrieveUpdateAPIView):
    """Shows and updates the profile of a user."""
    queryset = UserProfile.objects.all()
    serializer_class = ProfileSerializer
    permission_classes = [IsAuthenticated & IsProfileOwnerOrReadOnly]
    lookup_field = 'user'


class BusinessProfileListView(generics.ListAPIView):
    """Lists all business profiles."""
    queryset = UserProfile.objects.filter(type='business')
    serializer_class = BusinessProfileSerializer


class CustomerProfileListView(generics.ListAPIView):
    """Lists all customer profiles."""
    queryset = UserProfile.objects.filter(type='customer')
    serializer_class = CustomerProfileSerializer
