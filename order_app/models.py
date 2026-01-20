from django.db import models
from django.contrib.auth.models import User


class Customer(models.Model):
    LIVE = 1
    DELETE = 0
    DELETE_CHOICE = ((LIVE, 'live'), (DELETE, 'delete'))
    name = models.CharField(max_length=200)
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='customer_profile')
    address = models.TextField()
    phone = models.CharField(max_length=15)
    delete_status = models.IntegerField(choices=DELETE_CHOICE, default=1)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.user.username


class Product(models.Model):
    name = models.CharField(max_length=200)
    price = models.IntegerField()
    description=models.TextField()

    def __str__(self):
        return self.name


class Order(models.Model):
    LIVE = 1
    DELETE = 0
    DELETE_CHOICE = ((LIVE, 'live'), (DELETE, 'delete'))
    FIRST_STAGE = 0
    ORDER_CONFIRMED = 1
    ORDER_PROCESSED = 2
    ORDER_DELIVERED = 3
    ORDER_CANCELED = 4
    STATUS_CHOICE = ((ORDER_CONFIRMED, 'ORDER_CONFIRMED'),
                     (ORDER_DELIVERED, 'ORDER_DELIVERED'),
                     (ORDER_PROCESSED, 'ORDER_PROCESSED'),
                     (ORDER_CANCELED, 'ORDER_CANCELED'))
    order_status = models.IntegerField(choices=STATUS_CHOICE, default=FIRST_STAGE)
    owner = models.ForeignKey(Customer, on_delete=models.SET_NULL, related_name='orders', null=True)
    delete_status = models.IntegerField(choices=DELETE_CHOICE, default=LIVE)
    total_amount = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return "order-{}-{}-".format(self.id, self.owner.name)


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.SET_NULL, null=True)
    quantity = models.PositiveIntegerField(default=1)
    price = models.IntegerField()

    def get_total_price(self):
        return self.price * self.quantity



