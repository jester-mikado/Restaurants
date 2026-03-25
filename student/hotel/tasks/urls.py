from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("menu/", views.food_menu, name="food-menu"),
    path("complete-order/", views.complete_order, name="complete-order"),
    path("bill/", views.bill, name="bill"),
    path("dashboard/login/", views.dashboard_login, name="dashboard-login"),
    path("dashboard/", views.dashboard_home, name="dashboard-home"),
    path("dashboard/orders/", views.dashboard_orders, name="dashboard-orders"),
    path(
        "dashboard/orders/<int:order_id>/complete/",
        views.complete_dashboard_order,
        name="dashboard-order-complete",
    ),
    path("dashboard/menu/", views.dashboard_menu, name="dashboard-menu"),
    path(
        "dashboard/menu/<int:item_id>/edit/",
        views.dashboard_menu_edit,
        name="dashboard-menu-edit",
    ),
    path(
        "dashboard/menu/<int:item_id>/toggle/",
        views.toggle_menu_item,
        name="dashboard-menu-toggle",
    ),
    path(
        "dashboard/menu/<int:item_id>/delete/",
        views.delete_menu_item,
        name="dashboard-menu-delete",
    ),
    path("dashboard/logout/", views.dashboard_logout, name="dashboard-logout"),
]
