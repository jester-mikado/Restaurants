from django import forms
from django.contrib.auth.forms import AuthenticationForm

from .models import MenuItem


class DashboardLoginForm(AuthenticationForm):
    username = forms.CharField(
        label="User ID",
        widget=forms.TextInput(attrs={"placeholder": "Enter user ID"}),
    )
    password = forms.CharField(
        label="Password",
        widget=forms.PasswordInput(attrs={"placeholder": "Enter password"}),
    )


class MenuItemForm(forms.ModelForm):
    image_url = forms.CharField(
        label="Image",
        widget=forms.TextInput(attrs={"placeholder": "Paste image URL"}),
    )

    class Meta:
        model = MenuItem
        fields = ["name", "image_url", "price", "category", "description"]
        widgets = {
            "name": forms.TextInput(attrs={"placeholder": "Dish name"}),
            "price": forms.NumberInput(attrs={"placeholder": "250", "step": "0.01", "min": "1"}),
            "category": forms.Select(),
            "description": forms.Textarea(
                attrs={"placeholder": "Write a short quote or description", "rows": 3}
            ),
        }

    def clean_name(self):
        name = self.cleaned_data["name"].strip()
        if len(name) < 3:
            raise forms.ValidationError("Name must be at least 3 characters.")
        existing = MenuItem.objects.filter(name__iexact=name)
        if self.instance.pk:
            existing = existing.exclude(pk=self.instance.pk)
        if existing.exists():
            raise forms.ValidationError("A dish with this name already exists.")
        return name

    def clean_description(self):
        description = self.cleaned_data["description"].strip()
        if len(description) < 8:
            raise forms.ValidationError("Description must be at least 8 characters.")
        return description

    def clean_image_url(self):
        image_url = self.cleaned_data["image_url"].strip()
        if len(image_url) < 5:
            raise forms.ValidationError("Please enter a valid image value.")
        if not image_url.startswith(("http://", "https://")):
            image_url = f"https://{image_url}"
        return image_url
