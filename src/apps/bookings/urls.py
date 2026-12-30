from django.urls import path

from . import views

app_name = "bookings"

urlpatterns = [
    path("cart/", views.cart_view, name="cart"),
    path("cart/add/<slug:slug>/", views.add_to_cart, name="add_to_cart"),
    path("cart/remove/<str:key>/", views.remove_from_cart, name="remove_from_cart"),
    path("cart/update/", views.update_cart, name="update_cart"),
    path("checkout/", views.checkout_page, name="checkout_page"),
    path("checkout/verify/", views.checkout, name="checkout"),
    path("checkout/create-order/", views.create_payment_order, name="create_payment_order"),
    path("checkout/payment-event/", views.payment_event, name="payment_event"),
    path("payment/success/<str:booking_id>/", views.payment_success, name="payment_success"),
]
