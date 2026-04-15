from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages

from .models import Product, Order
from .forms import ProductForm, OrderForm
from collections import defaultdict
import json


# 🔐 LOGIN
def user_login(request):
    if request.user.is_authenticated:
        return redirect('admin_dashboard' if request.user.is_superuser else 'user_dashboard')

    if request.method == 'POST':
        user = authenticate(
            request,
            username=request.POST.get('username'),
            password=request.POST.get('password')
        )

        if user:
            login(request, user)
            return redirect('admin_dashboard' if user.is_superuser else 'user_dashboard')
        else:
            return render(request, 'login.html', {'error': 'Invalid credentials'})

    return render(request, 'login.html')


# 🚪 LOGOUT
@login_required
def user_logout(request):
    logout(request)
    return redirect('login')


# 👑 ADMIN DASHBOARD
@login_required
def admin_dashboard(request):
    if not request.user.is_superuser:
        return HttpResponse("Unauthorized", status=403)

    products = Product.objects.all()
    names = [p.name for p in products]
    quantities = [p.quantity for p in products]

    return render(request, 'admin_dashboard.html', {
        'products': products,
        'names': names,
        'quantities': quantities,
        'total_stock': sum(quantities),
        'low_stock': sum(1 for p in products if p.quantity < p.reorder_level),
        'is_admin': True
    })


# 👤 USER DASHBOARD
@login_required
def user_dashboard(request):
    products = Product.objects.all()

    names = [p.name for p in products]
    quantities = [p.quantity for p in products]

    return render(request, 'user_dashboard.html', {
        'products': products,
        'names': names,
        'quantities': quantities,
        'total_stock': sum(quantities),
        'low_stock': sum(1 for p in products if p.quantity < p.reorder_level),
        'is_admin': False
    })


# ➕ ADD PRODUCT
@login_required
def add_product(request):
    if not request.user.is_superuser:
        return HttpResponse("Unauthorized", status=403)

    form = ProductForm(request.POST or None)

    if form.is_valid():
        form.save()
        messages.success(request, "✅ Product added successfully!")
        return redirect('inventory_page')

    return render(request, 'form.html', {'form': form})


# ✏️ UPDATE PRODUCT
@login_required
def update_product(request, id):
    if not request.user.is_superuser:
        return HttpResponse("Unauthorized", status=403)

    product = get_object_or_404(Product, id=id)
    form = ProductForm(request.POST or None, instance=product)

    if form.is_valid():
        form.save()
        messages.success(request, "✏️ Product updated successfully!")
        return redirect('inventory_page')

    return render(request, 'form.html', {'form': form})


# ❌ DELETE PRODUCT
@login_required
def delete_product(request, id):
    if not request.user.is_superuser:
        return HttpResponse("Unauthorized", status=403)

    get_object_or_404(Product, id=id).delete()
    messages.success(request, "🗑️ Product deleted!")
    return redirect('inventory_page')


# 🧾 SIGNUP
def user_signup(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        role = request.POST.get('role')

        if User.objects.filter(username=username).exists():
            return render(request, 'signup.html', {'error': 'Username already exists'})

        user = User.objects.create_user(username=username, password=password)

        # 🔐 Secure admin creation
        if role == "admin" and request.user.is_authenticated and request.user.is_superuser:
            user.is_superuser = True
            user.is_staff = True

        user.save()
        messages.success(request, "🎉 Account created successfully!")
        return redirect('login')

    return render(request, 'signup.html')


# 📦 INVENTORY
@login_required
def inventory_page(request):
    products = Product.objects.all()

    # ✅ get unique categories
    categories = Product.objects.values_list('category', flat=True).distinct()

    return render(request, 'inventory.html', {
        'products': products,
        'categories': categories
    })


# 🛒 ORDERS LIST
@login_required
def orders(request):
    if not request.user.is_superuser:
        return HttpResponse("Unauthorized", status=403)

    orders = Order.objects.all().order_by('-date')

    total_sales = 0

    for o in orders:
        o.total_price = o.product.price * o.quantity
        total_sales += o.total_price

    return render(request, 'orders.html', {
        'orders': orders,
        'total_sales': total_sales
    })


# ❌ DELETE ORDER
@login_required
def delete_order(request, id):
    if not request.user.is_superuser:
        return HttpResponse("Unauthorized", status=403)

    order = get_object_or_404(Order, id=id)

    order.product.quantity += order.quantity
    order.product.save()

    order.delete()
    messages.success(request, "🗑️ Order deleted & stock restored!")

    return redirect('orders')


# 📊 REPORTS
@login_required
def reports(request):
    orders = Order.objects.all()

    # 🔵 Grouped product data
    product_data = defaultdict(int)

    for o in orders:
        product_data[o.product.name] += o.quantity

    names = list(product_data.keys())
    quantities = list(product_data.values())

    # 📅 Raw data for filtering
    raw_orders = []
    months_set = set()

    for o in orders:
        month = o.date.strftime("%b %Y")
        months_set.add(month)

        raw_orders.append({
            "name": o.product.name,
            "quantity": o.quantity,
            "price": float(o.product.price),
            "date": o.date.strftime("%Y-%m-%d"),
            "month": month
        })

    total_sales = sum(o.product.price * o.quantity for o in orders)

    return render(request, 'reports.html', {
        'names': names,
        'quantities': quantities,
        'months': list(months_set),
        'raw_orders': json.dumps(raw_orders),
        'total_sales': total_sales
    })

# ➕ CREATE ORDER
@login_required
def create_order(request):
    form = OrderForm(request.POST or None)

    if form.is_valid():
        order = form.save(commit=False)
        product = order.product

        if order.quantity > 0 and product.quantity >= order.quantity:
            product.quantity -= order.quantity
            product.save()
            order.save()

            messages.success(request, "✅ Order placed successfully!")
            return redirect('orders')
        else:
            messages.error(request, "❌ Not enough stock!")
            return redirect('create_order')

    return render(request, 'create_order.html', {
        'form': form,
        'products': Product.objects.all()
    })