
from django.urls import path
from . import views

app_name = 'orders'

urlpatterns = [
    path('', views.home, name='home'),
    path('menu/<str:token>/', views.menu_by_table, name='menu_by_table'),
    path('api/menu/<int:item_id>/add/', views.api_add_to_cart, name='api_add_to_cart'),
    path('cart/', views.cart_view, name='cart'),
    path('cart/update/', views.update_cart, name='update_cart'),
    path('checkout/', views.checkout, name='checkout'),
    path('order-success/<int:order_id>/', views.order_success, name='order_success'),
    path('staff/orders/', views.staff_orders, name='staff_orders'),
]