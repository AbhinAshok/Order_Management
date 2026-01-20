from django.shortcuts import get_object_or_404
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated, IsAdminUser
from rest_framework.response import Response
from rest_framework import status

from django.contrib.auth.models import User
from rest_framework.views import APIView

from .models import Product, Order
from .serializers import *



@api_view(['POST'])
@permission_classes([AllowAny])
def register_view(request):
    serializer = RegisterSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    serializer.save()

    return Response(
        {"message": "Customer registered successfully"},
        status=status.HTTP_201_CREATED
    )


@api_view(['POST'])
@permission_classes([AllowAny])
def create_admin_user(request):
    if User.objects.filter(is_staff=True).exists():
        return Response(
            {"detail": "Admin already exists"},
            status=status.HTTP_400_BAD_REQUEST
        )

    user = User.objects.create_user(
        username=request.data['username'],
        password=request.data['password'],
        is_staff=True,
        is_superuser=True
    )

    return Response(
        {"message": "Admin user created successfully"},
        status=status.HTTP_201_CREATED
    )
@api_view(['GET', 'POST'])
@permission_classes([AllowAny])
def product_list(request):
    if request.method == 'GET':
        products = Product.objects.all()
        serializer = ProductSerializer(products, many=True)
        return Response(serializer.data)

    if not request.user.is_staff:
        return Response(
            {"detail": "Admin access required"},
            status=status.HTTP_403_FORBIDDEN
        )

    serializer = ProductSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    serializer.save()

    return Response(serializer.data, status=status.HTTP_201_CREATED)




@api_view(['GET', 'PUT', 'PATCH', 'DELETE'])
@permission_classes([AllowAny])
def product_detail(request, pk):
    try:
        product = Product.objects.get(pk=pk)
    except Product.DoesNotExist:
        return Response(
            {"detail": "Product not found"},
            status=status.HTTP_404_NOT_FOUND
        )

    if request.method == 'GET':
        serializer = ProductSerializer(product)
        return Response(serializer.data)

    if not request.user.is_staff:
        return Response(
            {"detail": "Admin access required"},
            status=status.HTTP_403_FORBIDDEN
        )

    if request.method in ['PUT', 'PATCH']:
        serializer = ProductSerializer(
            product,
            data=request.data,
            partial=(request.method == 'PATCH')
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    if request.method == 'DELETE':
        product.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)



@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def delete_product(request, pk):
    user = request.user

    if not user.is_staff:
        return Response(
            {"detail": "Only admin can delete products."},
            status=status.HTTP_403_FORBIDDEN
        )

    product = get_object_or_404(Product, pk=pk)
    product.delete()

    return Response(
        {"message": "Product deleted successfully."},
        status=status.HTTP_204_NO_CONTENT
    )

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_order(request):
    user = request.user


    if user.is_staff:
        return Response(
            {"detail": "Admins cannot create orders."},
            status=status.HTTP_403_FORBIDDEN
        )


    if not hasattr(user, 'customer_profile'):
        return Response(
            {"detail": "Customer profile not found."},
            status=status.HTTP_400_BAD_REQUEST
        )

    items = request.data.get('items')

    if not items or not isinstance(items, list):
        return Response(
            {"detail": "Items must be a non-empty list."},
            status=status.HTTP_400_BAD_REQUEST
        )

    customer = user.customer_profile

    order = Order.objects.create(
        owner=customer,
        order_status=Order.FIRST_STAGE
    )

    total_amount = 0

    for item in items:
        product_id = item.get('product_id')
        quantity = item.get('quantity', 1)

        if not product_id:
            return Response(
                {"detail": "product_id is required."},
                status=status.HTTP_400_BAD_REQUEST
            )

        product = get_object_or_404(Product, id=product_id)

        quantity = int(quantity)
        price = product.price
        item_total = price * quantity
        total_amount += item_total

        OrderItem.objects.create(
            order=order,
            product=product,
            quantity=quantity,
            price=price
        )

    order.total_amount = total_amount
    order.save(update_fields=['total_amount'])

    serializer = OrderSerializer(order)
    return Response(serializer.data, status=status.HTTP_201_CREATED)



@api_view(['GET'])
@permission_classes([IsAuthenticated])
def order_list(request):
    user = request.user


    if user.is_staff:
        orders = Order.objects.all().order_by('-created_at')


    else:
        orders = Order.objects.filter(
            owner__user=user
        ).order_by('-created_at')

    serializer = OrderSerializer(orders, many=True)
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def order_detail(request, pk):
    try:
        order = Order.objects.get(pk=pk)
    except Order.DoesNotExist:
        return Response(
            {"detail": "Order not found"},
            status=status.HTTP_404_NOT_FOUND
        )

    if not request.user.is_staff and order.owner.user != request.user:
        return Response(
            {"detail": "Not allowed"},
            status=status.HTTP_403_FORBIDDEN
        )

    serializer = OrderSerializer(order)
    return Response(serializer.data)




@api_view(['POST'])
@permission_classes([IsAdminUser])
def update_order_status(request, pk):
    try:
        order = Order.objects.get(pk=pk)
    except Order.DoesNotExist:
        return Response(
            {"detail": "Order not found"},
            status=status.HTTP_404_NOT_FOUND
        )

    status_value = request.data.get('order_status')

    if status_value is None:
        return Response(
            {"detail": "order_status is required"},
            status=status.HTTP_400_BAD_REQUEST
        )

    try:
        status_value = int(status_value)
    except ValueError:
        return Response(
            {"detail": "order_status must be an integer"},
            status=status.HTTP_400_BAD_REQUEST
        )

    valid_statuses = dict(Order.STATUS_CHOICE).keys()

    if status_value not in valid_statuses:
        return Response(
            {"detail": "Invalid order status"},
            status=status.HTTP_400_BAD_REQUEST
        )

    order.order_status = status_value
    order.save()

    return Response({"message": "Order status updated successfully"})


@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def cancel_order(request, pk):
    user = request.user
    order = get_object_or_404(Order, pk=pk)


    if user.is_staff:
        order.delete()
        return Response(
            {"message": "Order deleted by admin"},
            status=status.HTTP_204_NO_CONTENT
        )



    order.delete()
    return Response(
        {"message": "Order Cancelled successfully."},
        status=status.HTTP_204_NO_CONTENT
    )


