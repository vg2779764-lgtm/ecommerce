from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.utils import timezone

from .models import (
    Product,
    Category,
    Cart,
    Wishlist,
    Order,
    OrderItem,
    ShippingAddress,
    Payment,
)


# ======================
# Home Page
# ======================

def home(request):
    categories = Category.objects.all()
    products = Product.objects.all()[:8]

    category_products = []
    for category in categories:
        category_products.append({
            'category': category,
            'products': Product.objects.filter(category=category)[:4]
        })

    special_offers = [
        {
            'tag': 'Sale',
            'title': 'Summer markdowns',
            'description': 'Shop hot deals across fashion, electronics, and home.',
            'cta': 'Shop deals'
        },
        {
            'tag': 'New',
            'title': 'Fresh arrivals',
            'description': 'Discover styles and products added this week.',
            'cta': 'Explore now'
        },
        {
            'tag': 'Limited',
            'title': 'Flash offers',
            'description': 'Grab limited-stock items before they sell out.',
            'cta': 'View offers'
        }
    ]

    reviews = [
        {
            'quote': 'Fast delivery and excellent product quality.',
            'initials': 'AL',
            'name': 'Aisha L.',
            'role': 'Happy customer'
        },
        {
            'quote': 'A seamless shopping experience from start to finish.',
            'initials': 'TB',
            'name': 'Tariq B.',
            'role': 'Verified buyer'
        },
        {
            'quote': 'Great selection of categories and easy checkout.',
            'initials': 'SR',
            'name': 'Sara R.',
            'role': 'Repeat shopper'
        }
    ]

    return render(request, 'store/home.html', {
        'categories': categories,
        'products': products,
        'category_products': category_products,
        'special_offers': special_offers,
        'reviews': reviews,
    })


# ======================
# Shop Page
# ======================

@login_required
def shop(request):
    products = Product.objects.all()
    categories = Category.objects.all()

    return render(request, 'store/shop.html', {
        'products': products,
        'categories': categories
    })


def login_view(request):
    if request.user.is_authenticated:
        return redirect('home')

    next_url = request.GET.get('next', request.POST.get('next', ''))
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect(next_url or 'home')
    else:
        form = AuthenticationForm()

    return render(request, 'store/login.html', {
        'form': form,
        'next': next_url
    })


def signup(request):
    if request.user.is_authenticated:
        return redirect('home')

    next_url = request.GET.get('next', request.POST.get('next', ''))
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect(next_url or 'home')
    else:
        form = UserCreationForm()

    return render(request, 'store/signup.html', {
        'form': form,
        'next': next_url
    })


def logout_view(request):
    logout(request)
    return redirect('home')


# ======================
# Product Detail
# ======================

@login_required
def product_detail(request, slug):
    product = get_object_or_404(Product, slug=slug)

    review_model = globals().get('Review')
    reviews = review_model.objects.filter(product=product) if review_model else []

    return render(request, 'product_detail.html', {
        'product': product,
        'reviews': reviews
    })


# ======================
# Category Products
# ======================

@login_required
def category_products(request, slug):
    category = get_object_or_404(
        Category,
        slug=slug
    )

    products = Product.objects.filter(
        category=category
    )

    return render(request, 'category_products.html', {
        'category': category,
        'products': products
    })


# ======================
# Search Product
# ======================

@login_required
def search_product(request):

    query = request.GET.get('q')

    products = Product.objects.filter(
        name__icontains=query
    )

    return render(request, 'store/search.html', {
        'products': products,
        'query': query
    })


# ======================
# Add To Cart
# ======================

@login_required
def add_to_cart(request, product_id):

    product = get_object_or_404(
        Product,
        id=product_id
    )

    cart_item, created = Cart.objects.get_or_create(
        user=request.user,
        product=product
    )

    if not created:
        cart_item.quantity += 1
        cart_item.save()

    return redirect('cart')


# ======================
# Cart Page
# ======================

@login_required
def cart(request):

    cart_items = Cart.objects.filter(
        user=request.user
    )

    subtotal = sum(
        item.total_price()
        for item in cart_items
    )
    shipping = 20 if subtotal > 0 else 0
    total = subtotal + shipping

    return render(request, 'store/cart.html', {
        'cart_items': cart_items,
        'subtotal': subtotal,
        'shipping': shipping,
        'total': total
    })


# ======================
# Remove Cart Item
# ======================

@login_required
def remove_cart(request, cart_id):

    item = get_object_or_404(
        Cart,
        id=cart_id,
        user=request.user
    )

    item.delete()

    return redirect('cart')


# ======================
# Update Cart Quantity
# ======================

@login_required
def update_cart(request):
    if request.method == 'POST':
        cart_id = request.POST.get('cart_id')
        quantity = request.POST.get('quantity')

        if cart_id and quantity is not None:
            try:
                quantity = int(quantity)
            except ValueError:
                quantity = 1

            item = get_object_or_404(
                Cart,
                id=cart_id,
                user=request.user
            )

            if quantity <= 0:
                item.delete()
            else:
                item.quantity = quantity
                item.save()

    return redirect('cart')


# ======================
# Wishlist
# ======================

@login_required
def wishlist(request):

    items = Wishlist.objects.filter(
        user=request.user
    )

    return render(request, 'storewishlist.html', {
        'items': items
    })


# ======================
# Add Wishlist
# ======================

@login_required
def add_wishlist(request, product_id):

    product = get_object_or_404(
        Product,
        id=product_id
    )

    Wishlist.objects.get_or_create(
        user=request.user,
        product=product
    )

    return redirect('store/wishlist')


# ======================
# Checkout
# ======================

@login_required
def checkout(request):

    cart_items = Cart.objects.filter(
        user=request.user
    )

    subtotal = sum(
        item.total_price()
        for item in cart_items
    )
    shipping = 20 if subtotal > 0 else 0
    total = subtotal + shipping

    return render(request, 'store/checkout.html', {
        'cart_items': cart_items,
        'subtotal': subtotal,
        'shipping': shipping,
        'total': total
    })


# ======================
# Place Order
# ======================

@login_required
def place_order(request):
    if request.method != 'POST':
        return redirect('checkout')

    cart_items = Cart.objects.filter(
        user=request.user
    )

    if not cart_items.exists():
        return redirect('cart')

    full_name = request.POST.get('full_name', '').strip()
    phone = request.POST.get('phone', '').strip()
    address = request.POST.get('address', '').strip()
    city = request.POST.get('city', '').strip()
    state = request.POST.get('state', '').strip()
    country = request.POST.get('country', 'India').strip()
    postal_code = request.POST.get('postal_code', '').strip()

    if not all([full_name, phone, address, city, state, postal_code]):
        messages.error(request, 'Please complete all shipping fields before placing your order.')
        return redirect('checkout')

    shipping_address = ShippingAddress.objects.create(
        user=request.user,
        full_name=full_name,
        phone=phone,
        address=address,
        city=city,
        state=state,
        pincode=postal_code,
        country=country
    )

    subtotal = sum(item.total_price() for item in cart_items)
    shipping_amount = 20 if subtotal > 0 else 0
    total = subtotal + shipping_amount

    order = Order.objects.create(
        user=request.user,
        shipping_address=shipping_address,
        total_amount=total
    )

    for item in cart_items:
        OrderItem.objects.create(
            order=order,
            product=item.product,
            quantity=item.quantity,
            price=item.product.price
        )

    Payment.objects.create(
        order=order,
        payment_id=f"PAY{order.id}{timezone.now().strftime('%Y%m%d%H%M%S')}",
        amount=total
    )

    cart_items.delete()

    return redirect('order_invoice', order_id=order.id)


# ======================
# Order Success
# ======================

@login_required
def order_success(request):
    return render(request, 'store/order_success.html')


# ======================
# Invoice
# ======================

@login_required
def order_invoice(request, order_id):
    order = get_object_or_404(
        Order,
        id=order_id,
        user=request.user
    )

    payment = getattr(order, 'payment', None)

    return render(request, 'store/order_invoice.html', {
        'order': order,
        'items': order.items.all(),
        'payment': payment
    })


# ======================
# My Orders
# ======================

@login_required
def my_orders(request):

    orders = Order.objects.filter(
        user=request.user
    ).order_by('-created_at')

    return render(request, 'store/orders.html', {
        'orders': orders
    })


# ======================
# Contact Page
# ======================

def contact(request):
    return render(request, 'store/contact.html')


# ======================
# About Page
# ======================

def about(request):
    return render(request, 'store/about.html')


@login_required
def products(request):
    products = Product.objects.all()

    return render(request, 'store/product-display.html', {
        'products': products
    })


