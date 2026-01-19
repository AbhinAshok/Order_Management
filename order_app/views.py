from django.shortcuts import render
from rest_framework import status, viewsets
from rest_framework.views import APIView
from rest_framework.response import Response

from rest_framework.permissions import AllowAny, IsAuthenticated, IsAdminUser

from django.contrib.auth.models import User
from rest_framework.decorators import action

from .models import Product, Order
from .serializers import *




class RegisterView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer =CustomerSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(
            {"message": "Customer registered successfully"},
            status=status.HTTP_201_CREATED
        )


class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer


    def get_permissions(self):
        if self.request.method in ['POST', 'PUT', 'PATCH', 'DELETE']:
            return [IsAdminUser()]


        return [AllowAny()]




class OrderViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user

        # Admin can see all orders
        if user.is_staff:
            return Order.objects.all().order_by('-created_at')


        return Order.objects.filter(owner=user.customer_profile).order_by('-created_at')

    def get_serializer_class(self):
        if self.action == 'create':
            return OrderCreateSerializer
        return OrderSerializer

    def create(self, request, *args, **kwargs):
        serializer = OrderCreateSerializer(
            data=request.data,
            context={'request': request}
        )
        serializer.is_valid(raise_exception=True)
        order = serializer.save()

        read_serializer = OrderSerializer(order)
        return Response(
            read_serializer.data,
            status=status.HTTP_201_CREATED
        )

    @action(
        detail=True,
        methods=['post'],
        permission_classes=[IsAdminUser]
    )
    def update_status(self, request, pk=None):
        order = self.get_object()
        status_value = request.data.get('order_status')

        valid_statuses = dict(Order.STATUS_CHOICE).keys()

        if int(status_value) not in valid_statuses:
            return Response(
                {"error": "Invalid order status"},
                status=status.HTTP_400_BAD_REQUEST
            )

        order.order_status = status_value
        order.save()

        return Response(
            {"message": "Order status updated successfully"}
        )


product_list = ProductViewSet.as_view({
    'get': 'list',
    'post': 'create'
})

product_detail = ProductViewSet.as_view({
    'get': 'retrieve',
    'put': 'update',
    'patch': 'partial_update',
    'delete': 'destroy'
})


order_list = OrderViewSet.as_view({
    'get': 'list',
    'post': 'create'
})

order_detail = OrderViewSet.as_view({
    'get': 'retrieve'
})

order_update_status = OrderViewSet.as_view({
    'post': 'update_status'
})