from django.test import TestCase
from django.urls import reverse

from .models import MenuItem, Order
from .views import ensure_dashboard_user, ensure_menu_items


class HotelSiteTests(TestCase):
    def setUp(self):
        ensure_menu_items()
        ensure_dashboard_user()

    def test_home_page_loads(self):
        response = self.client.get(reverse("home"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Skyline Restaurant")

    def test_complete_order_creates_bill(self):
        ids = list(MenuItem.objects.filter(is_available=True).values_list("id", flat=True)[:2])
        response = self.client.post(reverse("complete-order"), {"selected_items": ids})
        self.assertRedirects(response, reverse("bill"))
        self.assertEqual(Order.objects.count(), 1)

        bill_response = self.client.get(reverse("bill"))
        self.assertContains(bill_response, "Order Summary")

    def test_bill_empty_before_order(self):
        response = self.client.get(reverse("bill"))
        self.assertContains(response, "Rs. 0.00")

    def test_dashboard_login_page_loads(self):
        response = self.client.get(reverse("dashboard-login"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Dashboard Login")

    def test_dashboard_can_add_menu_item(self):
        self.client.login(username="manager", password="manager123")
        response = self.client.post(
            reverse("dashboard-menu"),
            {
                "name": "Citrus Tart",
                "image_url": "sample-image.jpg",
                "price": "199.00",
                "category": "dessert",
                "description": "Bright and smooth tart finish.",
            },
        )
        self.assertRedirects(response, reverse("dashboard-menu"))
        self.assertTrue(MenuItem.objects.filter(name="Citrus Tart").exists())

    def test_dashboard_can_edit_menu_item(self):
        self.client.login(username="manager", password="manager123")
        item = MenuItem.objects.first()
        response = self.client.post(
            reverse("dashboard-menu-edit", args=[item.id]),
            {
                "name": item.name,
                "image_url": item.image_url,
                "price": "333.00",
                "category": item.category,
                "description": "Updated dish description for editing.",
            },
        )
        self.assertRedirects(response, reverse("dashboard-menu"))
        item.refresh_from_db()
        self.assertEqual(str(item.price), "333.00")

    def test_dashboard_can_delete_menu_item(self):
        self.client.login(username="manager", password="manager123")
        item = MenuItem.objects.create(
            name="Delete Me Dish",
            image_url="https://example.com/delete.jpg",
            price="150.00",
            category="starter",
            description="Dish to remove fully.",
            display_order=99,
            is_available=True,
        )
        response = self.client.post(reverse("dashboard-menu-delete", args=[item.id]))
        self.assertRedirects(response, reverse("dashboard-menu"))
        self.assertFalse(MenuItem.objects.filter(id=item.id).exists())

    def test_public_pages_close_dashboard_session(self):
        self.client.login(username="manager", password="manager123")
        response = self.client.get(reverse("home"))
        self.assertEqual(response.status_code, 200)
        dashboard_response = self.client.get(reverse("dashboard-home"))
        self.assertRedirects(
            dashboard_response,
            f"{reverse('dashboard-login')}?next={reverse('dashboard-home')}",
        )
