from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import User, UserAddress, ProductReview, CustomerInquiry, SpiceProduct, SpiceCategory

class CustomerRegistrationForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput(attrs={
        'class': 'w-full px-4 py-2.5 rounded bg-surface border border-outline-variant focus:border-secondary focus:outline-none text-on-surface font-body-md',
        'placeholder': 'Create secure password (min 6 characters)'
    }))
    confirm_password = forms.CharField(widget=forms.PasswordInput(attrs={
        'class': 'w-full px-4 py-2.5 rounded bg-surface border border-outline-variant focus:border-secondary focus:outline-none text-on-surface font-body-md',
        'placeholder': 'Confirm your password'
    }))

    class Meta:
        model = User
        fields = ['full_name', 'email', 'phone_number']
        widgets = {
            'full_name': forms.TextInput(attrs={
                'class': 'w-full px-4 py-2.5 rounded bg-surface border border-outline-variant focus:border-secondary focus:outline-none text-on-surface font-body-md',
                'placeholder': 'Enter full name'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'w-full px-4 py-2.5 rounded bg-surface border border-outline-variant focus:border-secondary focus:outline-none text-on-surface font-body-md',
                'placeholder': 'name@example.com'
            }),
            'phone_number': forms.TextInput(attrs={
                'class': 'w-full px-4 py-2.5 rounded bg-surface border border-outline-variant focus:border-secondary focus:outline-none text-on-surface font-body-md',
                'placeholder': '+91 98765 43210'
            }),
        }

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        confirm_password = cleaned_data.get('confirm_password')
        if password and confirm_password and password != confirm_password:
            raise forms.ValidationError("Passwords do not match. Please verify and try again.")
        return cleaned_data

    def save(self, commit=True):
        user = super().save(commit=False)
        user.username = self.cleaned_data['email']
        user.role = 'user'
        user.set_password(self.cleaned_data['password'])
        if commit:
            user.save()
        return user


class CustomerLoginForm(forms.Form):
    email = forms.EmailField(widget=forms.EmailInput(attrs={
        'class': 'w-full px-4 py-2.5 rounded bg-surface border border-outline-variant focus:border-secondary focus:outline-none text-on-surface font-body-md',
        'placeholder': 'Enter registered email'
    }))
    password = forms.CharField(widget=forms.PasswordInput(attrs={
        'class': 'w-full px-4 py-2.5 rounded bg-surface border border-outline-variant focus:border-secondary focus:outline-none text-on-surface font-body-md',
        'placeholder': 'Enter password'
    }))


class UserAddressForm(forms.ModelForm):
    class Meta:
        model = UserAddress
        fields = ['address', 'pincode', 'is_default']
        widgets = {
            'address': forms.Textarea(attrs={
                'rows': 3,
                'class': 'w-full px-4 py-2.5 rounded bg-surface border border-outline-variant focus:border-secondary focus:outline-none text-on-surface font-body-md',
                'placeholder': 'Door No, Estate Road, City / District, State'
            }),
            'pincode': forms.TextInput(attrs={
                'class': 'w-full px-4 py-2.5 rounded bg-surface border border-outline-variant focus:border-secondary focus:outline-none text-on-surface font-body-md',
                'placeholder': '685554'
            }),
            'is_default': forms.CheckboxInput(attrs={
                'class': 'w-4 h-4 text-primary accent-primary rounded'
            }),
        }


class ProductReviewForm(forms.ModelForm):
    class Meta:
        model = ProductReview
        fields = ['rating', 'review_text']
        widgets = {
            'rating': forms.Select(choices=[(5, '5 Stars - Exceptional Botanical Aroma'), (4, '4 Stars - High Quality Harvest'), (3, '3 Stars - Standard Grade'), (2, '2 Stars - Fair'), (1, '1 Star - Below Grade')], attrs={
                'class': 'w-full px-4 py-2.5 rounded bg-surface border border-outline-variant focus:border-secondary focus:outline-none text-on-surface font-body-md'
            }),
            'review_text': forms.Textarea(attrs={
                'rows': 3,
                'class': 'w-full px-4 py-2.5 rounded bg-surface border border-outline-variant focus:border-secondary focus:outline-none text-on-surface font-body-md',
                'placeholder': 'Share your culinary sensory notes, aroma observations, or cooking results...'
            }),
        }


class CustomerInquiryForm(forms.ModelForm):
    class Meta:
        model = CustomerInquiry
        fields = ['name', 'email', 'phone', 'subject', 'message']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'w-full px-4 py-2.5 rounded bg-surface border border-outline-variant focus:border-secondary focus:outline-none text-on-surface font-body-md',
                'placeholder': 'Your Full Name'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'w-full px-4 py-2.5 rounded bg-surface border border-outline-variant focus:border-secondary focus:outline-none text-on-surface font-body-md',
                'placeholder': 'contact@estate.com'
            }),
            'phone': forms.TextInput(attrs={
                'class': 'w-full px-4 py-2.5 rounded bg-surface border border-outline-variant focus:border-secondary focus:outline-none text-on-surface font-body-md',
                'placeholder': 'Phone Number (Optional)'
            }),
            'subject': forms.TextInput(attrs={
                'class': 'w-full px-4 py-2.5 rounded bg-surface border border-outline-variant focus:border-secondary focus:outline-none text-on-surface font-body-md',
                'placeholder': 'Bulk Sourcing / HORECA Order / Sourcing Question'
            }),
            'message': forms.Textarea(attrs={
                'rows': 4,
                'class': 'w-full px-4 py-2.5 rounded bg-surface border border-outline-variant focus:border-secondary focus:outline-none text-on-surface font-body-md',
                'placeholder': 'Specify requirement quantities or harvest batch inquiries...'
            }),
        }


class SpiceProductForm(forms.ModelForm):
    class Meta:
        model = SpiceProduct
        fields = ['category', 'name', 'botanical_name', 'package_weight', 'price', 'stock_quantity', 'batch_lot', 'harvest_grade', 'piperine_percent', 'altitude', 'curing_time', 'description', 'image_url', 'is_active']
        widgets = {
            'category': forms.Select(attrs={'class': 'w-full px-4 py-2.5 rounded bg-surface border border-outline-variant focus:border-secondary focus:outline-none text-on-surface'}),
            'name': forms.TextInput(attrs={'class': 'w-full px-4 py-2.5 rounded bg-surface border border-outline-variant focus:border-secondary focus:outline-none text-on-surface'}),
            'botanical_name': forms.TextInput(attrs={'class': 'w-full px-4 py-2.5 rounded bg-surface border border-outline-variant focus:border-secondary focus:outline-none text-on-surface'}),
            'package_weight': forms.TextInput(attrs={'class': 'w-full px-4 py-2.5 rounded bg-surface border border-outline-variant focus:border-secondary focus:outline-none text-on-surface'}),
            'price': forms.NumberInput(attrs={'class': 'w-full px-4 py-2.5 rounded bg-surface border border-outline-variant focus:border-secondary focus:outline-none text-on-surface'}),
            'stock_quantity': forms.NumberInput(attrs={'class': 'w-full px-4 py-2.5 rounded bg-surface border border-outline-variant focus:border-secondary focus:outline-none text-on-surface'}),
            'batch_lot': forms.TextInput(attrs={'class': 'w-full px-4 py-2.5 rounded bg-surface border border-outline-variant focus:border-secondary focus:outline-none text-on-surface'}),
            'harvest_grade': forms.TextInput(attrs={'class': 'w-full px-4 py-2.5 rounded bg-surface border border-outline-variant focus:border-secondary focus:outline-none text-on-surface'}),
            'piperine_percent': forms.TextInput(attrs={'class': 'w-full px-4 py-2.5 rounded bg-surface border border-outline-variant focus:border-secondary focus:outline-none text-on-surface'}),
            'altitude': forms.TextInput(attrs={'class': 'w-full px-4 py-2.5 rounded bg-surface border border-outline-variant focus:border-secondary focus:outline-none text-on-surface'}),
            'curing_time': forms.TextInput(attrs={'class': 'w-full px-4 py-2.5 rounded bg-surface border border-outline-variant focus:border-secondary focus:outline-none text-on-surface'}),
            'description': forms.Textarea(attrs={'rows': 3, 'class': 'w-full px-4 py-2.5 rounded bg-surface border border-outline-variant focus:border-secondary focus:outline-none text-on-surface'}),
            'image_url': forms.URLInput(attrs={'class': 'w-full px-4 py-2.5 rounded bg-surface border border-outline-variant focus:border-secondary focus:outline-none text-on-surface'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'w-4 h-4 text-primary accent-primary'}),
        }
