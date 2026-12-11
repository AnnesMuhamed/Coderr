from django.contrib.auth.models import User
from django.db.models import Q
from django.shortcuts import get_object_or_404
from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from orders_app.api.permissions import (
    IsCustomerUserOrReadOnly,
    IsOrderBusinessUserOrAdmin,
)
from orders_app.api.serializers import OrderCreateSerializer, OrderSerializer
from orders_app.models import Order


def get_business_user(business_user_id):
    """Returns the business user or raises a 404 error."""
    return get_object_or_404(
        User, id=business_user_id, profile__type='business'
    )


class OrderListCreateView(generics.ListCreateAPIView):
    """Lists the orders of the user and lets customers create orders."""

    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated & IsCustomerUserOrReadOnly]

    def get_queryset(self):
        """Returns only orders where the user is customer or business."""
        user = self.request.user
        return Order.objects.filter(
            Q(customer_user=user) | Q(business_user=user)
        )

    def create(self, request, *args, **kwargs):
        """Creates the order and returns it with all fields."""
        serializer = OrderCreateSerializer(data=request.data)
        if serializer.is_valid():
            order = serializer.save(customer_user=request.user)
            data = OrderSerializer(order).data
            return Response(data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class OrderDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Lets the business user update and admins delete an order."""

    queryset = Order.objects.all()
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated & IsOrderBusinessUserOrAdmin]


class OrderCountView(APIView):
    """Returns the number of open orders of a business user."""

    def get(self, request, business_user_id):
        user = get_business_user(business_user_id)
        count = Order.objects.filter(
            business_user=user, status='in_progress'
        ).count()
        return Response({'order_count': count})


class CompletedOrderCountView(APIView):
    """Returns the number of completed orders of a business user."""

    def get(self, request, business_user_id):
        user = get_business_user(business_user_id)
        count = Order.objects.filter(
            business_user=user, status='completed'
        ).count()
        return Response({'completed_order_count': count})
