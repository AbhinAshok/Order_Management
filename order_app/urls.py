from django.urls import path

from . import views
from . views import *

urlpatterns = [
    path('register/', RegisterView.as_view(), name='register'),

    # Products
    path('products/', product_list, name='product-list'),
    path('products/<int:pk>/', product_detail, name='product-detail'),

    # Orders
    path('orders/', order_list, name='order-list'),
    path('orders/<int:pk>/', order_detail, name='order-detail'),
    path('orders/<int:pk>/status/', order_update_status, name='order-update-status'),
]