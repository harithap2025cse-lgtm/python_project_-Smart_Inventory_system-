from django.urls import path
from .views import (
    user_login, user_logout, user_signup,   
    admin_dashboard, user_dashboard,
    add_product, update_product, delete_product,
    inventory_page, orders, delete_order,
    create_order, reports
)

urlpatterns = [
    path('login/', user_login, name='login'),
    path('logout/', user_logout, name='logout'),
    path('signup/', user_signup, name='signup'),

    path('admin-dashboard/', admin_dashboard, name='admin_dashboard'),
    path('user-dashboard/', user_dashboard, name='user_dashboard'),

    path('add/', add_product, name='add_product'),
    path('update/<int:id>/', update_product, name='update_product'),
    path('delete/<int:id>/', delete_product, name='delete_product'),

    path('inventory/', inventory_page, name='inventory_page'),
    path('orders/', orders, name='orders'),
    path('reports/', reports, name='reports'),

    path('create-order/', create_order, name='create_order'),
    path('delete-order/<int:id>/', delete_order, name='delete_order'),
]