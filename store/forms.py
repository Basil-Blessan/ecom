import re
from datetime import date
from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import User, UserAddress, ProductReview, CustomerInquiry, SpiceProduct, SpiceCategory

class CustomerRegistrationForm(forms.ModelForm):
    full_name = forms.CharField(
        max_length=255,
        required=True,
        widget=forms.TextInput(attrs={
            'id': 'id_full_name',
            'class': 'w-full px-4 py-2.5 rounded bg-surface border border-outline-variant focus:border-secondary focus:outline-none text-on-surface font-body-md transition-colors',
            'placeholder': 'Enter full name (letters only)',
            'autocomplete': 'name'
        })
    )
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            'id': 'id_email',
            'class': 'w-full px-4 py-2.5 rounded bg-surface border border-outline-variant focus:border-secondary focus:outline-none text-on-surface font-body-md transition-colors',
            'placeholder': 'name@example.com',
            'autocomplete': 'email'
        })
    )
    phone_number = forms.CharField(
        required=True,
        max_length=10,
        min_length=10,
        error_messages={
            'min_length': 'Phone number must be exactly 10 digits.',
            'max_length': 'Phone number must be exactly 10 digits.',
            'required': 'Contact phone number is required.'
        },
        widget=forms.TextInput(attrs={
            'id': 'id_phone_number',
            'class': 'w-full px-4 py-2.5 rounded bg-surface border border-outline-variant focus:border-secondary focus:outline-none text-on-surface font-body-md transition-colors',
            'placeholder': '10-digit mobile number (e.g. 9876543210)',
            'maxlength': '10',
            'inputmode': 'numeric',
            'pattern': '[0-9]{10}',
            'autocomplete': 'tel'
        })
    )
    password = forms.CharField(
        required=True,
        widget=forms.PasswordInput(attrs={
            'id': 'id_password',
            'class': 'w-full px-4 py-2.5 rounded bg-surface border border-outline-variant focus:border-secondary focus:outline-none text-on-surface font-body-md transition-colors',
            'placeholder': 'Letters & numbers combination (min 6 chars)',
            'autocomplete': 'new-password'
        })
    )
    confirm_password = forms.CharField(
        required=True,
        widget=forms.PasswordInput(attrs={
            'id': 'id_confirm_password',
            'class': 'w-full px-4 py-2.5 rounded bg-surface border border-outline-variant focus:border-secondary focus:outline-none text-on-surface font-body-md transition-colors',
            'placeholder': 'Confirm your password',
            'autocomplete': 'new-password'
        })
    )
    date_of_birth = forms.DateField(
        label="Date of Birth",
        required=True,
        error_messages={
            'required': 'Date of birth is required.',
            'invalid': 'Please enter a valid date of birth (YYYY-MM-DD).'
        },
        widget=forms.DateInput(attrs={
            'type': 'date',
            'id': 'id_date_of_birth',
            'class': 'w-full px-4 py-2.5 rounded bg-surface border border-outline-variant focus:border-secondary focus:outline-none text-on-surface font-body-md transition-colors',
            'placeholder': 'YYYY-MM-DD'
        })
    )

    class Meta:
        model = User
        fields = ['full_name', 'email', 'phone_number', 'date_of_birth']

    def clean_full_name(self):
        full_name = self.cleaned_data.get('full_name', '').strip()
        if not full_name:
            raise forms.ValidationError("Full name is required.")
        # Validation 2: In the name field no numbers allowed
        if any(char.isdigit() for char in full_name):
            raise forms.ValidationError("Full name cannot contain any numbers. Please use letters only.")
        return full_name

    def clean_phone_number(self):
        phone_number = self.cleaned_data.get('phone_number', '').strip()
        if not phone_number:
            raise forms.ValidationError("Phone number is required.")
        # Validation 3: In phone field only numbers (10 digits)
        if not phone_number.isdigit():
            raise forms.ValidationError("Phone number must contain only numbers.")
        if len(phone_number) != 10:
            raise forms.ValidationError("Phone number must be exactly 10 digits.")
        return phone_number

    def clean_password(self):
        password = self.cleaned_data.get('password', '')
        if len(password) < 6:
            raise forms.ValidationError("Password must be at least 6 characters long.")
        # Validation 1: Password should be a combination of numbers and letters
        has_letters = bool(re.search(r'[A-Za-z]', password))
        has_numbers = bool(re.search(r'\d', password))
        if not (has_letters and has_numbers):
            raise forms.ValidationError("Password must be a combination of both letters and numbers.")
        return password

    def clean_date_of_birth(self):
        dob = self.cleaned_data.get('date_of_birth')
        if not dob:
            raise forms.ValidationError("Date of birth is required.")

        today = date.today()
        if dob > today:
            raise forms.ValidationError("Date of birth cannot be in the future.")

        return dob

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        confirm_password = cleaned_data.get('confirm_password')
        if password and confirm_password and password != confirm_password:
            self.add_error('confirm_password', "Passwords do not match. Please verify and try again.")
        return cleaned_data

    def save(self, commit=True):
        user = super().save(commit=False)
        user.username = self.cleaned_data['email']
        user.role = 'user'
        user.date_of_birth = self.cleaned_data.get('date_of_birth')
        user.set_password(self.cleaned_data['password'])
        if commit:
            user.save()
        return user


class CustomerLoginForm(forms.Form):
    email = forms.EmailField(
        label="Email Address",
        widget=forms.EmailInput(attrs={
            'id': 'id_email',
            'class': 'w-full px-4 py-2.5 rounded bg-surface border border-outline-variant focus:border-secondary focus:outline-none text-on-surface font-body-md',
            'placeholder': 'Enter registered email',
            'autocomplete': 'email'
        })
    )
    password = forms.CharField(
        label="Password",
        widget=forms.PasswordInput(attrs={
            'id': 'id_password',
            'class': 'w-full px-4 py-2.5 rounded bg-surface border border-outline-variant focus:border-secondary focus:outline-none text-on-surface font-body-md',
            'placeholder': 'Enter password',
            'autocomplete': 'current-password'
        })
    )
    date_of_birth = forms.DateField(
        label="Date of Birth",
        required=False,
        widget=forms.DateInput(attrs={
            'type': 'date',
            'id': 'id_date_of_birth',
            'class': 'w-full px-4 py-2.5 rounded bg-surface border border-outline-variant focus:border-secondary focus:outline-none text-on-surface font-body-md',
            'placeholder': 'YYYY-MM-DD'
        })
    )

    def clean(self):
        cleaned_data = super().clean()
        email = cleaned_data.get('email', '').strip().lower()
        dob = cleaned_data.get('date_of_birth')

        # Check if login is for an administrator (rockadmin@gmail.com or admin role)
        is_admin = False
        if email:
            if email == 'rockadmin@gmail.com':
                is_admin = True
            else:
                user_match = User.objects.filter(email__iexact=email).first()
                if user_match and user_match.is_admin_user:
                    is_admin = True

        # Date of birth is NOT needed for admin login
        if is_admin:
            return cleaned_data

        # For customers, Date of Birth IS required and must be age 25 to 40
        if not dob:
            self.add_error('date_of_birth', "Date of birth is required for customer login.")
            return cleaned_data

        today = date.today()
        if dob > today:
            self.add_error('date_of_birth', "Date of birth cannot be in the future.")
            return cleaned_data

        age = today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))
        if age < 25 or age > 40:
            self.add_error(
                'date_of_birth',
                f"Access Denied: Only customers between 25 and 40 years of age can log in successfully (Your age: {age} years)."
            )

        return cleaned_data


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
    category = forms.ModelChoiceField(
        queryset=SpiceCategory.objects.all().order_by('id'),
        empty_label="— Select Category & Origin —",
        widget=forms.Select(attrs={'class': 'w-full px-4 py-2.5 rounded bg-surface border border-outline-variant focus:border-secondary focus:outline-none text-on-surface font-sans'}),
        label="Category & Origin"
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk:
            self.fields['name'].disabled = True
            self.fields['name'].widget.attrs['readonly'] = 'readonly'
            self.fields['name'].widget.attrs['class'] = (
                self.fields['name'].widget.attrs.get('class', '') +
                ' bg-surface-container opacity-75 cursor-not-allowed border-dashed'
            )
            self.fields['name'].help_text = "Product name cannot be edited once created."

    def clean_name(self):
        if self.instance and self.instance.pk:
            return self.instance.name
        return self.cleaned_data.get('name')

    def clean_stock_quantity(self):
        qty = self.cleaned_data.get('stock_quantity')
        if qty is None:
            raise forms.ValidationError("Stock quantity is required.")
        if qty < 0:
            raise forms.ValidationError("Stock quantity cannot be less than 0.")
        return max(0, qty)

    class Meta:
        model = SpiceProduct
        fields = ['category', 'name', 'botanical_name', 'package_weight', 'price', 'stock_quantity', 'batch_lot', 'harvest_grade', 'piperine_percent', 'altitude', 'curing_time', 'description', 'image_url', 'is_active']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'w-full px-4 py-2.5 rounded bg-surface border border-outline-variant focus:border-secondary focus:outline-none text-on-surface'}),
            'botanical_name': forms.TextInput(attrs={'class': 'w-full px-4 py-2.5 rounded bg-surface border border-outline-variant focus:border-secondary focus:outline-none text-on-surface'}),
            'package_weight': forms.TextInput(attrs={'class': 'w-full px-4 py-2.5 rounded bg-surface border border-outline-variant focus:border-secondary focus:outline-none text-on-surface'}),
            'price': forms.NumberInput(attrs={'class': 'w-full px-4 py-2.5 rounded bg-surface border border-outline-variant focus:border-secondary focus:outline-none text-on-surface'}),
            'stock_quantity': forms.NumberInput(attrs={
                'class': 'w-full px-4 py-2.5 rounded bg-surface border border-outline-variant focus:border-secondary focus:outline-none text-on-surface font-mono',
                'min': '0',
                'step': '1',
                'oninput': "if(this.value < 0) this.value = 0;"
            }),
            'batch_lot': forms.TextInput(attrs={'class': 'w-full px-4 py-2.5 rounded bg-surface border border-outline-variant focus:border-secondary focus:outline-none text-on-surface'}),
            'harvest_grade': forms.TextInput(attrs={'class': 'w-full px-4 py-2.5 rounded bg-surface border border-outline-variant focus:border-secondary focus:outline-none text-on-surface'}),
            'piperine_percent': forms.TextInput(attrs={'class': 'w-full px-4 py-2.5 rounded bg-surface border border-outline-variant focus:border-secondary focus:outline-none text-on-surface'}),
            'altitude': forms.TextInput(attrs={'class': 'w-full px-4 py-2.5 rounded bg-surface border border-outline-variant focus:border-secondary focus:outline-none text-on-surface'}),
            'curing_time': forms.TextInput(attrs={'class': 'w-full px-4 py-2.5 rounded bg-surface border border-outline-variant focus:border-secondary focus:outline-none text-on-surface'}),
            'description': forms.Textarea(attrs={'rows': 3, 'class': 'w-full px-4 py-2.5 rounded bg-surface border border-outline-variant focus:border-secondary focus:outline-none text-on-surface'}),
            'image_url': forms.URLInput(attrs={'class': 'w-full px-4 py-2.5 rounded bg-surface border border-outline-variant focus:border-secondary focus:outline-none text-on-surface'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'w-4 h-4 text-primary accent-primary'}),
        }
