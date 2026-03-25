from decimal import Decimal

from django.db import models


class MenuItem(models.Model):
    class Category(models.TextChoices):
        STARTER = "starter", "Starter"
        MAIN = "main", "Main"
        DESSERT = "dessert", "Dessert"

    name = models.CharField(max_length=120, unique=True)
    category = models.CharField(max_length=20, choices=Category.choices)
    description = models.CharField(max_length=255)
    price = models.DecimalField(max_digits=8, decimal_places=2)
    image_url = models.URLField()
    display_order = models.PositiveIntegerField(default=0)
    is_available = models.BooleanField(default=True)

    class Meta:
        ordering = ["category", "display_order", "name"]

    def __str__(self) -> str:
        return self.name


class Order(models.Model):
    is_completed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    total = models.DecimalField(
        max_digits=10, decimal_places=2, default=Decimal("0.00")
    )

    def __str__(self) -> str:
        return f"Order #{self.pk}"


class OrderItem(models.Model):
    order = models.ForeignKey(Order, related_name="items", on_delete=models.CASCADE)
    menu_item = models.ForeignKey(MenuItem, on_delete=models.PROTECT)
    price_at_order = models.DecimalField(max_digits=8, decimal_places=2)

    def __str__(self) -> str:
        return f"{self.menu_item.name} ({self.order_id})"
