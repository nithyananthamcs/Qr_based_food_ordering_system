

from django.shortcuts import render, get_object_or_404, redirect
from .models import Table, Category, MenuItem, Order, OrderItem
from django.http import JsonResponse
from django.views.decorators.http import require_POST


def home(request):
    tables = Table.objects.filter(is_active=True)
    return render(request, 'orders/home.html', {'tables': tables})


def menu_by_table(request, token):
    table = get_object_or_404(Table, token=token, is_active=True)
    categories = Category.objects.prefetch_related('items').all()

    
    request.session['table_token'] = token

    return render(request, 'orders/menu.html', {
        'table': table,
        'categories': categories
    })




def _get_cart(request):
    return request.session.get('cart', {})


def _save_cart(request, cart):
    request.session['cart'] = cart
    request.session.modified = True


@require_POST
def api_add_to_cart(request, item_id):
    cart = _get_cart(request)
    qty = int(request.POST.get("qty", 1))

    cart[str(item_id)] = cart.get(str(item_id), 0) + qty
    _save_cart(request, cart)

    return JsonResponse({
        "success": True,
        "cart_count": sum(cart.values())
    })


def cart_view(request):
    cart = _get_cart(request)
    items = []
    total = 0

    
    table_name = None
    token = request.session.get("table_token")
    if token:
        try:
            table_name = Table.objects.get(token=token).name
        except Table.DoesNotExist:
            pass

    
    for sid, qty in cart.items():
        try:
            mi = MenuItem.objects.get(id=int(sid))
            subtotal = mi.price * qty

            items.append({
                "item": mi,
                "qty": qty,
                "subtotal": subtotal,
                "table_name": table_name,
            })

            total += subtotal

        except MenuItem.DoesNotExist:
            continue

    return render(request, "orders/cart.html", {
        "items": items,
        "total": total,
        "table_name": table_name
    })


@require_POST
def update_cart(request):
    cart = {}

    for key, val in request.POST.items():
        if key.startswith("qty_"):
            item_id = key.split("_")[1]

            if val.isdigit():
                qty = int(val)
                if qty > 0:
                    cart[item_id] = qty

    _save_cart(request, cart)
    return redirect("orders:cart")


@require_POST
def checkout(request):
    
    table = None
    table_token = request.session.get("table_token")

    if table_token:
        try:
            table = Table.objects.get(token=table_token)
        except Table.DoesNotExist:
            table = None

    
    cart = _get_cart(request)
    if not cart:
        return redirect("orders:home")

    
    total_amount = 0
    for sid, qty in cart.items():
        try:
            mi = MenuItem.objects.get(id=int(sid))
            total_amount += mi.price * qty
        except MenuItem.DoesNotExist:
            pass

    
    order = Order.objects.create(
        table=table,
        total_amount=total_amount
    )

    
    for sid, qty in cart.items():
        try:
            mi = MenuItem.objects.get(id=int(sid))
            subtotal = mi.price * qty  
            OrderItem.objects.create(
                order=order,
                menu_item=mi,
                quantity=qty,
                subtotal=subtotal   
            )

        except MenuItem.DoesNotExist:
            continue

    
    request.session.pop("cart", None)

    return redirect("orders:order_success", order_id=order.id)


def order_success(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    return render(request, "orders/order_success.html", {"order": order})


def staff_orders(request):
    orders = Order.objects.order_by("-created_at")[:50]
    return render(request, "orders/staff_orders.html", {"orders": orders})