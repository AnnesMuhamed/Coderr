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


class OrderListCreateView(generics.ListCreateAPIView):
    """Lists the orders of the user and lets customers create orders."""

    serializer_class = OrderSerializer
    permission_class = [IsAuthenticated & IsCustomerUserOrReadOnly]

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