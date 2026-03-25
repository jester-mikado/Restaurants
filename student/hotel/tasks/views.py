from decimal import Decimal

from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db.models.deletion import ProtectedError
from django.db.models import Max, Sum
from django.shortcuts import get_object_or_404, redirect, render

from .forms import DashboardLoginForm, MenuItemForm
from .models import MenuItem, Order, OrderItem


MENU_SEED = [
    {
        "name": "Truffle Mushroom Arancini",
        "category": MenuItem.Category.STARTER,
        "description": "Crisp risotto bites with parmesan snow and garlic aioli.",
        "price": Decimal("280.00"),
        "image_url": "https://images.unsplash.com/photo-1544025162-d76694265947?auto=format&fit=crop&w=900&q=80",
        "display_order": 1,
    },
    {
        "name": "Saffron Paneer Skewers",
        "category": MenuItem.Category.STARTER,
        "description": "Charred cottage cheese, mint glaze, and citrus onions.",
        "price": Decimal("240.00"),
        "image_url": "https://images.unsplash.com/photo-1543332164-6e82f355badc?auto=format&fit=crop&w=900&q=80",
        "display_order": 2,
    },
    {
        "name": "Coastal Prawn Bisque",
        "category": MenuItem.Category.STARTER,
        "description": "Velvety shellfish broth with herb oil and toasted brioche.",
        "price": Decimal("310.00"),
        "image_url": "https://images.unsplash.com/photo-1547592180-85f173990554?auto=format&fit=crop&w=900&q=80",
        "display_order": 3,
    },
    {
        "name": "Smoked Butter Chicken",
        "category": MenuItem.Category.MAIN,
        "description": "Signature tandoor chicken with silky tomato fenugreek gravy.",
        "price": Decimal("460.00"),
        "image_url": "https://images.unsplash.com/photo-1603894584373-5ac82b2ae398?auto=format&fit=crop&w=900&q=80",
        "display_order": 1,
    },
    {
        "name": "Herb Crusted Sea Bass",
        "category": MenuItem.Category.MAIN,
        "description": "Pan-roasted bass, lemon beurre blanc, and asparagus ribbons.",
        "price": Decimal("590.00"),
        "image_url": "https://images.unsplash.com/photo-1559847844-5315695dadae?auto=format&fit=crop&w=900&q=80",
        "display_order": 2,
    },
    {
        "name": "Wild Forest Ravioli",
        "category": MenuItem.Category.MAIN,
        "description": "Spinach pasta, ricotta filling, sage butter, and hazelnut dust.",
        "price": Decimal("420.00"),
        "image_url": "https://images.unsplash.com/photo-1551183053-bf91a1d81141?auto=format&fit=crop&w=900&q=80",
        "display_order": 3,
    },
    {
        "name": "Rose Pistachio Kunafa",
        "category": MenuItem.Category.DESSERT,
        "description": "Golden pastry layers, cream filling, and rose syrup drizzle.",
        "price": Decimal("220.00"),
        "image_url": "https://images.unsplash.com/photo-1551024601-bec78aea704b?auto=format&fit=crop&w=900&q=80",
        "display_order": 1,
    },
    {
        "name": "Dark Chocolate Dome",
        "category": MenuItem.Category.DESSERT,
        "description": "Warm molten center with cocoa nib crunch and vanilla bean gelato.",
        "price": Decimal("260.00"),
        "image_url": "https://images.unsplash.com/photo-1563805042-7684c019e1cb?auto=format&fit=crop&w=900&q=80",
        "display_order": 2,
    },
    {
        "name": "Tropical Mango Pavlova",
        "category": MenuItem.Category.DESSERT,
        "description": "Meringue shell, whipped cream, and fresh mango pearls.",
        "price": Decimal("210.00"),
        "image_url": "https://images.unsplash.com/photo-1488477181946-6428a0291777?auto=format&fit=crop&w=900&q=80",
        "display_order": 3,
    },
]


def ensure_menu_items():
    for item in MENU_SEED:
        MenuItem.objects.update_or_create(name=item["name"], defaults=item)


def ensure_dashboard_user():
    username = "manager"
    password = "manager123"
    if not User.objects.filter(username=username).exists():
        user = User.objects.create_user(username=username, password=password)
        user.is_staff = True
        user.save(update_fields=["is_staff"])


def nav_context(request):
    return {"bill_ready": bool(request.session.get("completed_order_id"))}


def close_dashboard_session(request):
    if request.user.is_authenticated:
        logout(request)


def available_menu_context():
    return {
        "starters": MenuItem.objects.filter(
            category=MenuItem.Category.STARTER, is_available=True
        ),
        "mains": MenuItem.objects.filter(
            category=MenuItem.Category.MAIN, is_available=True
        ),
        "desserts": MenuItem.objects.filter(
            category=MenuItem.Category.DESSERT, is_available=True
        ),
    }


def dashboard_nav():
    return {
        "dashboard_links": [
            {"label": "Overview", "url_name": "dashboard-home"},
            {"label": "Orders", "url_name": "dashboard-orders"},
            {"label": "Edit Menu", "url_name": "dashboard-menu"},
        ]
    }


def home(request):
    close_dashboard_session(request)
    ensure_menu_items()
    context = {
        **nav_context(request),
        **available_menu_context(),
        "hero_stats": [
            {"value": "Chef Special", "label": "Signature plates crafted fresh every day"},
            {"value": "Live Kitchen", "label": "Flames, aroma, and plated perfection"},
            {"value": "Fine Dining", "label": "Elegant ambience with rich restaurant vibes"},
        ],
        "hero_image": "https://images.unsplash.com/photo-1517248135467-4c7edcad34c4?auto=format&fit=crop&w=1200&q=80",
    }
    return render(request, "tasks/home.html", context)


def food_menu(request):
    close_dashboard_session(request)
    ensure_menu_items()
    context = {
        **nav_context(request),
        **available_menu_context(),
    }
    return render(request, "tasks/food_menu.html", context)


def complete_order(request):
    if request.method != "POST":
        return redirect("home")

    selected_ids = request.POST.getlist("selected_items")
    if not selected_ids:
        messages.error(request, "Please add at least one dish before completing the order.")
        return redirect("home")

    menu_items = list(
        MenuItem.objects.filter(id__in=selected_ids, is_available=True).order_by(
            "category", "display_order"
        )
    )
    if not menu_items:
        messages.error(request, "The selected dishes could not be found.")
        return redirect("home")

    order = Order.objects.create()
    total = Decimal("0.00")
    for menu_item in menu_items:
        OrderItem.objects.create(
            order=order,
            menu_item=menu_item,
            price_at_order=menu_item.price,
        )
        total += menu_item.price

    order.total = total
    order.save(update_fields=["total"])
    request.session["completed_order_id"] = order.id
    return redirect("bill")


def bill(request):
    close_dashboard_session(request)
    order_id = request.session.get("completed_order_id")
    order = None
    if order_id:
        order = get_object_or_404(
            Order.objects.prefetch_related("items__menu_item"), id=order_id
        )

    context = {
        **nav_context(request),
        "order": order,
        "service_charge": Decimal("0.00") if not order else order.total * Decimal("0.10"),
        "tax": Decimal("0.00") if not order else order.total * Decimal("0.05"),
    }
    return render(request, "tasks/bill.html", context)


def dashboard_login(request):
    ensure_dashboard_user()
    if request.user.is_authenticated:
        return redirect("dashboard-home")

    form = DashboardLoginForm(request, data=request.POST or None)
    if request.method == "POST" and form.is_valid():
        login(request, form.get_user())
        return redirect("dashboard-home")

    return render(request, "tasks/dashboard_login.html", {"form": form})


@login_required(login_url="dashboard-login")
def dashboard_home(request):
    latest_orders = Order.objects.order_by("-created_at")[:10]
    context = {
        **dashboard_nav(),
        "active_tab": "dashboard-home",
        "total_orders": Order.objects.count(),
        "pending_orders": Order.objects.filter(is_completed=False).count(),
        "available_items": MenuItem.objects.filter(is_available=True).count(),
        "latest_orders": latest_orders,
        "sales_total": Order.objects.aggregate(total=Sum("total"))["total"] or Decimal("0.00"),
    }
    return render(request, "tasks/dashboard_home.html", context)


@login_required(login_url="dashboard-login")
def dashboard_orders(request):
    orders = Order.objects.prefetch_related("items__menu_item").order_by("-created_at")[:10]
    context = {
        **dashboard_nav(),
        "active_tab": "dashboard-orders",
        "orders": orders,
    }
    return render(request, "tasks/dashboard_orders.html", context)


@login_required(login_url="dashboard-login")
def complete_dashboard_order(request, order_id):
    if request.method == "POST":
        order = get_object_or_404(Order, id=order_id)
        order.is_completed = True
        order.save(update_fields=["is_completed"])
        messages.success(request, f"Order #{order.id} marked as completed.")
    return redirect("dashboard-orders")


@login_required(login_url="dashboard-login")
def dashboard_menu(request):
    form = MenuItemForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        next_order = (
            MenuItem.objects.filter(category=form.cleaned_data["category"]).aggregate(
                max_order=Max("display_order")
            )["max_order"]
            or 0
        )
        menu_item = form.save(commit=False)
        menu_item.display_order = next_order + 1
        menu_item.is_available = True
        menu_item.save()
        messages.success(request, f"{menu_item.name} added to the menu.")
        return redirect("dashboard-menu")

    context = {
        **dashboard_nav(),
        "active_tab": "dashboard-menu",
        "menu_items": MenuItem.objects.all().order_by("category", "display_order", "name"),
        "form": form,
    }
    return render(request, "tasks/dashboard_menu.html", context)


@login_required(login_url="dashboard-login")
def dashboard_menu_edit(request, item_id):
    menu_item = get_object_or_404(MenuItem, id=item_id)
    form = MenuItemForm(request.POST or None, instance=menu_item)
    if request.method == "POST" and form.is_valid():
        updated_item = form.save()
        messages.success(request, f"{updated_item.name} updated successfully.")
        return redirect("dashboard-menu")

    context = {
        **dashboard_nav(),
        "active_tab": "dashboard-menu",
        "form": form,
        "menu_item": menu_item,
    }
    return render(request, "tasks/dashboard_menu_edit.html", context)


@login_required(login_url="dashboard-login")
def toggle_menu_item(request, item_id):
    if request.method == "POST":
        menu_item = get_object_or_404(MenuItem, id=item_id)
        menu_item.is_available = not menu_item.is_available
        menu_item.save(update_fields=["is_available"])
        state = "visible" if menu_item.is_available else "hidden"
        messages.success(request, f"{menu_item.name} is now {state} on the user menu.")
    return redirect("dashboard-menu")


@login_required(login_url="dashboard-login")
def delete_menu_item(request, item_id):
    if request.method == "POST":
        menu_item = get_object_or_404(MenuItem, id=item_id)
        item_name = menu_item.name
        try:
            menu_item.delete()
            messages.success(request, f"{item_name} deleted permanently.")
        except ProtectedError:
            messages.error(
                request,
                f"{item_name} cannot be deleted because it is already part of an order.",
            )
    return redirect("dashboard-menu")


@login_required(login_url="dashboard-login")
def dashboard_logout(request):
    logout(request)
    return redirect("dashboard-login")
