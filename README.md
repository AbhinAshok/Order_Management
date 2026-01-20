# Order Management System – Django REST API

This is a backend Order Management System** built using Django and Django REST Framework.  
The project is completely API-based and supports role-based access for Admin and Customers.


 # Features

Authentication
- JWT-based authentication
- Customer registration via API
- Admin & Customer role separation

Products
- Admin can:
  - Create products
  - Update products
  - Delete products
- Customers can:
  - View product list

 Orders

- Customers can:
  - Create orders
  - View only their own orders
  - Delete their own orders
- Admin can:
  - View all orders
  - Update order status
  - Delete any order

Order Status

- FIRST_STAGE(CREATED-ORDER) - 0
- ORDER_CONFIRMED -1
- ORDER_PROCESSED -2
- ORDER_DELIVERED -3
- ORDER_CANCELED -4

Order status is stored as integers in DB and shown as readable strings in API responses.



Tech Stack

- Python
- Django
- Django REST Framework
- JWT Authentication
- SQLite 

# Setup Instructions


1. git clone https://github.com/AbhinAshok/Order_Management

cd order-management
 
2. Create Virtual Environment

python -m venv venv

3. Activate Virtual Environment

Windows
venv\Scripts\activate

macOS / Linux
source venv/bin/activate

4. Install Dependencies

pip install django

pip install djangorestframework

pip install djangorestframework-simplejwt

5. Apply Migrations

python manage.py makemigrations

python manage.py migrate

6️. Create Admin User (for API authentication)
python manage.py createsuperuser



7️. Run Development Server

python manage.py runserver


# ENDPOINTS 

user create API

- POST /api/register/ - register

- POST /api/token/ - login 


Product APIs


- GET /api/products/   - get all products 
- POST/api/products/create - create products (admin only)


- DELETE /api/products/<id>/delete/ (admin only)



Order APIs

Create Order (Customer Only)
- POST /api/orders/create/

Get Orders
- GET /api/orders/


Customer → Own orders only

Admin → All orders

Delete Order

- DELETE /api/orders/<id>/

Customer → Own orders

Admin → Any order


Update Order Status (Admin Only)

- POST /api/orders/<id>/status/





