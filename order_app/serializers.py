from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Customer, Product, Order, OrderItem


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'password']


class CustomerSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)

    class Meta:
        model = Customer
        fields = [
            'id',
            'user',
            'name',
            'address',
            'phone',
            'created_at',
            'updated_at',
        ]


class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = "__all__"

class OrderItemSerializer(serializers.ModelSerializer):
    product = ProductSerializer(read_only=True)

    class Meta:
        model = OrderItem
        fields = "__all__"

    def get_item_total(self, obj):
        return obj.price * obj.quantity

class OrderSerializer(serializers.ModelSerializer):
    owner = CustomerSerializer(read_only=True)
    items = OrderItemSerializer(many=True, read_only=True)

    class Meta:
        model = Order
        fields = "__all__"



class OrderItemCreateSerializer(serializers.Serializer):
    product_id = serializers.IntegerField()
    quantity = serializers.IntegerField(min_value=1)


class OrderCreateSerializer(serializers.Serializer):
    items = serializers.ListField()

    def create(self, validated_data):
        request = self.context['request']
        user = request.user

        if not hasattr(user, 'customer_profile'):
            raise serializers.ValidationError(
                "Only customers can create orders."
            )

        customer = user.customer_profile

        order = Order.objects.create(
            owner=customer
        )

        total_amount = 0
        items = validated_data.get('items', [])

        for item in items:
            product = Product.objects.get(id=item['product_id'])
            quantity = item.get('quantity', 1)

            OrderItem.objects.create(
                order=order,
                product=product,
                quantity=quantity,
                price=product.price
            )

            total_amount += product.price * quantity

        order.total_amount = total_amount
        order.save()

        return order


from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Customer


class RegisterSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)
    name = serializers.CharField()
    address = serializers.CharField()
    phone = serializers.CharField()

    def create(self, validated_data):
        user = User.objects.create_user(
            username=validated_data['username'],
            password=validated_data['password']
        )

        Customer.objects.create(
            user=user,
            name=validated_data['name'],
            address=validated_data['address'],
            phone=validated_data['phone']
        )

        return user


class OrderCancelSerializer(serializers.Serializer):
    reason = serializers.CharField(required=False, allow_blank=True)

    def validate(self, attrs):
        order = self.context['order']

        if not order.can_cancel():
            raise serializers.ValidationError(
                "Order cannot be cancelled at this stage."
            )
        return attrs