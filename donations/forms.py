from django import forms
from .models import Donation


class DonationForm(forms.ModelForm):
    expiry_time = forms.DateTimeField(
        widget=forms.DateTimeInput(
            attrs={'class': 'form-control', 'type': 'datetime-local'},
            format='%Y-%m-%dT%H:%M'
        ),
        input_formats=['%Y-%m-%dT%H:%M'],
    )
    pickup_deadline = forms.DateTimeField(
        required=False,
        widget=forms.DateTimeInput(
            attrs={'class': 'form-control', 'type': 'datetime-local'},
            format='%Y-%m-%dT%H:%M'
        ),
        input_formats=['%Y-%m-%dT%H:%M'],
    )

    class Meta:
        model = Donation
        fields = (
            'title', 'food_type', 'description', 'quantity', 'quantity_unit',
            'expiry_time', 'pickup_deadline', 'address', 'city', 'state',
            'pincode', 'latitude', 'longitude', 'image', 'is_refrigerated',
            'allergen_info', 'serving_size_notes'
        )
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Leftover Biryani'}),
            'food_type': forms.Select(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Describe the food...'}),
            'quantity': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.1'}),
            'quantity_unit': forms.Select(attrs={'class': 'form-control'}),
            'address': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Full pickup address'}),
            'city': forms.TextInput(attrs={'class': 'form-control'}),
            'state': forms.TextInput(attrs={'class': 'form-control'}),
            'pincode': forms.TextInput(attrs={'class': 'form-control', 'maxlength': '10'}),
            'latitude': forms.HiddenInput(),
            'longitude': forms.HiddenInput(),
            'image': forms.FileInput(attrs={'class': 'form-control', 'accept': 'image/*'}),
            'is_refrigerated': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'allergen_info': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Any allergens? (nuts, dairy, gluten...)'}),
            'serving_size_notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Serving size or additional notes'}),
        }
