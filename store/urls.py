from django.urls import path
from .views import *
from store import views

urlpatterns = [

    # Home Page
    path('', home, name='home'),

     path('products/', products, name='products'),


    # Shop Page
    path('shop/', shop, name='shop'),

    # Product Detail
    path(
        'product/<slug:slug>/',
        product_detail,
        name='product_detail'
    ),

    # Category Products
    path(
        'category/<slug:slug>/',
        category_products,
        name='category_products'
    ),

    # Search Products
    path(
        'search/',
        search_product,
        name='search_product'
    ),

    # Cart
    path(
        'cart/',
        cart,
        name='cart'
    ),

    # Add To Cart
    path(
        'add-to-cart/<int:product_id>/',
        add_to_cart,
        name='add_to_cart'
    ),

    # Remove Cart Item
    path(
        'remove-cart/<int:cart_id>/',
        remove_cart,
        name='remove_cart'
    ),

    # Update Cart Quantity
    path(
        'update-cart/',
        update_cart,
        name='update_cart'
    ),

    # Wishlist
    path(
        'wishlist/',
        wishlist,
        name='wishlist'
    ),

    # Add Wishlist
    path(
        'add-wishlist/<int:product_id>/',
        add_wishlist,
        name='add_wishlist'
    ),

    # Login / Signup
    path(
        'login/',
        login_view,
        name='login'
    ),
    path(
        'signup/',
        signup,
        name='signup'
    ),
    path(
        'logout/',
        logout_view,
        name='logout'
    ),

    # Checkout
    path(
        'checkout/',
        checkout,
        name='checkout'
    ),

    # Place Order
    path(
        'place-order/',
        place_order,
        name='place_order'
    ),

    # Order Success
    path(
        'order-success/',
        order_success,
        name='order_success'
    ),

    # Order Invoice
    path(
        'order/<int:order_id>/invoice/',
        order_invoice,
        name='order_invoice'
    ),

    # My Orders
    path(
        'my-orders/',
        my_orders,
        name='my_orders'
    ),

    # About Page
    path(
        'about/',
        about,
        name='about'
    ),

    # Contact Page
    path(
        'contact/',
        contact,
        name='contact'
    ),
]