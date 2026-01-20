from django.urls import path

from . import views
from . views import *

urlpatterns = [
    path('register/', register_view,name='register'),
    path('admin-create/',create_admin_user,name='admin'),
    path('products/', product_list,name='products'),
    path('products/<int:pk>/', product_detail,name='product-details'),
    path('products/<int:pk>/delete/',delete_product,name='delete-product'),
    path('orders/', order_list,name='orders'),
    path('orders/<int:pk>/', order_detail,name='order-details'),
    path('orders/create/',create_order,name='order-create'),
    path('orders/<int:pk>/status/', update_order_status,name='order-status'),
    path('orders/<int:pk>/cancel/', cancel_order,name='order-cancel'),
]