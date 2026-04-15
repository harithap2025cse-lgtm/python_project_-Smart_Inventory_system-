from django import forms
from .models import Product, Order


class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = '__all__'

    def clean_quantity(self):
        qty = self.cleaned_data['quantity']
        if qty < 0:
            raise forms.ValidationError("Quantity cannot be negative ❌")
        return qty

    def clean_price(self):
        price = self.cleaned_data['price']
        if price < 0:
            raise forms.ValidationError("Price cannot be negative ❌")
        return price

    def clean_reorder_level(self):
        rl = self.cleaned_data['reorder_level']
        if rl < 0:
            raise forms.ValidationError("Reorder level cannot be negative ❌")
        return rl


class OrderForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ['product', 'quantity']

    def clean_quantity(self):
        qty = self.cleaned_data['quantity']
        if qty <= 0:
            raise forms.ValidationError("Quantity must be greater than 0 ❌")
        return qty