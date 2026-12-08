from django.test import TestCase
from store.forms import CustomerRegistrationForm

class RegistrationValidationTests(TestCase):
    def test_name_cannot_contain_numbers(self):
        """Validation 2: in the name field no numbers should be allowed"""
        form = CustomerRegistrationForm(data={
            'full_name': 'John Doe 123',
            'email': 'john@example.com',
            'phone_number': '9876543210',
            'date_of_birth': '1998-05-15',
            'password': 'Password123',
            'confirm_password': 'Password123'
        })
        self.assertFalse(form.is_valid())
        self.assertIn('full_name', form.errors)
        self.assertIn('cannot contain any numbers', form.errors['full_name'][0])

    def test_phone_must_be_numbers_only_and_10_digits(self):
        """Validation 3: in phone field only numbers should be able to get inserted (10 digit)"""
        # Less than 10 digits
        form_short = CustomerRegistrationForm(data={
            'full_name': 'John Doe',
            'email': 'john1@example.com',
            'phone_number': '98765',
            'date_of_birth': '1998-05-15',
            'password': 'Password123',
            'confirm_password': 'Password123'
        })
        self.assertFalse(form_short.is_valid())
        self.assertIn('phone_number', form_short.errors)

        # More than 10 digits
        form_long = CustomerRegistrationForm(data={
            'full_name': 'John Doe',
            'email': 'john2@example.com',
            'phone_number': '9876543210123',
            'date_of_birth': '1998-05-15',
            'password': 'Password123',
            'confirm_password': 'Password123'
        })
        self.assertFalse(form_long.is_valid())
        self.assertIn('phone_number', form_long.errors)

        # Non-numeric characters
        form_alpha = CustomerRegistrationForm(data={
            'full_name': 'John Doe',
            'email': 'john3@example.com',
            'phone_number': '98765abcde',
            'date_of_birth': '1998-05-15',
            'password': 'Password123',
            'confirm_password': 'Password123'
        })
        self.assertFalse(form_alpha.is_valid())
        self.assertIn('phone_number', form_alpha.errors)

    def test_password_must_combine_letters_and_numbers(self):
        """Validation 1: the password should be a combination of numbers and letters"""
        # Only letters
        form_letters = CustomerRegistrationForm(data={
            'full_name': 'John Doe',
            'email': 'john4@example.com',
            'phone_number': '9876543210',
            'date_of_birth': '1998-05-15',
            'password': 'SecretPassword',
            'confirm_password': 'SecretPassword'
        })
        self.assertFalse(form_letters.is_valid())
        self.assertIn('password', form_letters.errors)
        self.assertIn('combination of both letters and numbers', form_letters.errors['password'][0])

        # Only numbers
        form_numbers = CustomerRegistrationForm(data={
            'full_name': 'John Doe',
            'email': 'john5@example.com',
            'phone_number': '9876543210',
            'date_of_birth': '1998-05-15',
            'password': '123456789',
            'confirm_password': '123456789'
        })
        self.assertFalse(form_numbers.is_valid())
        self.assertIn('password', form_numbers.errors)
        self.assertIn('combination of both letters and numbers', form_numbers.errors['password'][0])

    def test_valid_registration_passes(self):
        """Valid registration satisfying all conditions passes cleanly"""
        form = CustomerRegistrationForm(data={
            'full_name': 'George Thomas',
            'email': 'george@rocklandspices.com',
            'phone_number': '9876543210',
            'date_of_birth': '1998-05-15',
            'password': 'EstatePassword2026',
            'confirm_password': 'EstatePassword2026'
        })
        self.assertTrue(form.is_valid(), form.errors)
        user = form.save()
        self.assertEqual(str(user.date_of_birth), '1998-05-15')

    def test_registration_requires_date_of_birth(self):
        """Registration without Date of Birth is rejected"""
        form = CustomerRegistrationForm(data={
            'full_name': 'George Thomas',
            'email': 'george1@rocklandspices.com',
            'phone_number': '9876543210',
            'date_of_birth': '',
            'password': 'EstatePassword2026',
            'confirm_password': 'EstatePassword2026'
        })
        self.assertFalse(form.is_valid())
        self.assertIn('date_of_birth', form.errors)

    def test_registration_under_25_allowed(self):
        """Registration with age under 25 is allowed (any age can register)"""
        from datetime import date
        today = date.today()
        dob = date(today.year - 20, today.month, today.day)
        form = CustomerRegistrationForm(data={
            'full_name': 'George Young',
            'email': 'george_young@rocklandspices.com',
            'phone_number': '9876543210',
            'date_of_birth': dob.isoformat(),
            'password': 'EstatePassword2026',
            'confirm_password': 'EstatePassword2026'
        })
        self.assertTrue(form.is_valid(), form.errors)
        user = form.save()
        self.assertEqual(user.date_of_birth, dob)

    def test_registration_over_40_allowed(self):
        """Registration with age over 40 is allowed (any age can register)"""
        from datetime import date
        today = date.today()
        dob = date(today.year - 45, today.month, today.day)
        form = CustomerRegistrationForm(data={
            'full_name': 'George Senior',
            'email': 'george_senior@rocklandspices.com',
            'phone_number': '9876543210',
            'date_of_birth': dob.isoformat(),
            'password': 'EstatePassword2026',
            'confirm_password': 'EstatePassword2026'
        })
        self.assertTrue(form.is_valid(), form.errors)
        user = form.save()
        self.assertEqual(user.date_of_birth, dob)


class AdminProductManagementPolicyTests(TestCase):
    def setUp(self):
        from decimal import Decimal
        from store.models import User, SpiceCategory, SpiceProduct
        from django.contrib.admin.sites import AdminSite
        from store.admin import SpiceProductAdmin

        self.category = SpiceCategory.objects.create(
            category_name='Idukki Highlands',
            origin_region='Idukki',
            description='Idukki spice plantations'
        )
        self.product = SpiceProduct.objects.create(
            category=self.category,
            name='Highland Green Cardamom',
            package_weight='250g',
            price=Decimal('1500.00'),
            stock_quantity=20,
            batch_lot='LOT-TEST-001',
            is_active=True
        )
        self.admin_user = User.objects.create(
            email='admin@test.com',
            username='admin@test.com',
            full_name='Admin Test',
            role='admin',
            is_staff=True,
            is_superuser=True
        )
        self.admin_user.set_password('AdminPass123')
        self.admin_user.save()

        self.customer = User.objects.create(
            email='customer@test.com',
            username='customer@test.com',
            full_name='Customer Test',
            role='user'
        )
        self.customer.set_password('CustomerPass123')
        self.customer.save()

        self.site = AdminSite()
        self.model_admin = SpiceProductAdmin(SpiceProduct, self.site)

    def test_product_model_delete_raises_permission_error(self):
        """Deleting a product at the model level must raise PermissionError"""
        with self.assertRaises(PermissionError):
            self.product.delete()
        # Ensure product still exists
        from store.models import SpiceProduct
        self.assertTrue(SpiceProduct.objects.filter(id=self.product.id).exists())

    def test_django_admin_has_delete_permission_is_false(self):
        """Django admin must disallow delete permission for SpiceProduct"""
        from django.test.client import RequestFactory
        factory = RequestFactory()
        request = factory.get('/admin/store/spiceproduct/')
        request.user = self.admin_user
        self.assertFalse(self.model_admin.has_delete_permission(request, self.product))

    def test_estate_admin_delete_endpoint_disallows_deletion(self):
        """The estate admin delete endpoint must not delete the product and redirect safely"""
        from store.models import SpiceProduct
        from django.urls import reverse

        self.client.login(username='admin@test.com', password='AdminPass123')
        url = reverse('admin_product_delete', args=[self.product.id])

        # GET request
        response = self.client.get(url)
        self.assertEqual(response.status_code, 302)
        self.assertTrue(SpiceProduct.objects.filter(id=self.product.id).exists())

        # POST request without safe action
        response = self.client.post(url)
        self.assertEqual(response.status_code, 302)
        self.assertTrue(SpiceProduct.objects.filter(id=self.product.id).exists())

    def test_estate_admin_can_hide_product(self):
        """Admin can toggle visibility to hide product from customer side"""
        from django.urls import reverse
        from store.models import SpiceProduct

        self.client.login(username='admin@test.com', password='AdminPass123')
        url = reverse('admin_products')

        response = self.client.post(url, {
            'toggle_visibility': '1',
            'product_id': self.product.id
        })
        self.assertEqual(response.status_code, 302)

        self.product.refresh_from_db()
        self.assertFalse(self.product.is_active)

        # Verify hidden product does not appear in customer catalog products
        catalog_url = reverse('catalog')
        cat_resp = self.client.get(catalog_url)
        self.assertNotIn(self.product, cat_resp.context['products'])
        self.assertEqual(cat_resp.context['products'].filter(id=self.product.id).count(), 0)

    def test_estate_admin_can_mark_sold_out(self):
        """Admin can mark product as sold out (stock_quantity=0)"""
        from django.urls import reverse

        self.client.login(username='admin@test.com', password='AdminPass123')
        url = reverse('admin_products')

        response = self.client.post(url, {
            'mark_sold_out': '1',
            'product_id': self.product.id
        })
        self.assertEqual(response.status_code, 302)

        self.product.refresh_from_db()
        self.assertEqual(self.product.stock_quantity, 0)
        self.assertTrue(self.product.is_sold_out)

    def test_estate_admin_cannot_edit_product_name_via_form(self):
        """Admin cannot edit the product name via the product edit form"""
        from django.urls import reverse
        from decimal import Decimal

        self.client.login(username='admin@test.com', password='AdminPass123')
        edit_url = reverse('admin_product_edit', args=[self.product.id])

        original_name = self.product.name
        response = self.client.post(edit_url, {
            'category': self.category.id,
            'name': 'Maliciously Changed Product Name',
            'package_weight': '500g',
            'price': '1600.00',
            'stock_quantity': 30,
            'batch_lot': 'LOT-TEST-002',
            'harvest_grade': 'AGMARK Special',
            'description': 'Updated description',
            'is_active': True,
        })
        self.assertEqual(response.status_code, 302)

        self.product.refresh_from_db()
        # Name must remain the original name
        self.assertEqual(self.product.name, original_name)
        # Other permitted fields like package_weight, price and stock_quantity do update
        self.assertEqual(self.product.package_weight, '500g')
        self.assertEqual(self.product.price, Decimal('1600.00'))
        self.assertEqual(self.product.stock_quantity, 30)

    def test_product_name_cannot_be_changed_at_model_level(self):
        """Directly altering product.name on an existing instance reverts to original name on save"""
        original_name = self.product.name
        self.product.name = 'Attempted Direct Rename'
        self.product.save()

        self.product.refresh_from_db()
        self.assertEqual(self.product.name, original_name)

    def test_django_admin_product_name_is_readonly_when_editing(self):
        """Django Admin makes product name readonly for existing instances, but editable for new"""
        readonly_existing = self.model_admin.get_readonly_fields(None, self.product)
        self.assertIn('name', readonly_existing)

        readonly_new = self.model_admin.get_readonly_fields(None, None)
        self.assertNotIn('name', readonly_new)

    def test_stock_quantity_cannot_be_negative_via_form(self):
        """Form validation rejects negative stock quantities"""
        from store.forms import SpiceProductForm

        form = SpiceProductForm(data={
            'category': self.category.id,
            'name': self.product.name,
            'package_weight': '250g',
            'price': '1500.00',
            'stock_quantity': -5,
            'batch_lot': 'LOT-TEST-001',
            'harvest_grade': 'AGMARK Special',
            'description': 'Description',
            'is_active': True,
        }, instance=self.product)
        self.assertFalse(form.is_valid())
        self.assertIn('stock_quantity', form.errors)

    def test_stock_quantity_cannot_be_negative_via_edit_view(self):
        """POST to product edit view rejects negative stock quantity"""
        from django.urls import reverse

        self.client.login(username='admin@test.com', password='AdminPass123')
        edit_url = reverse('admin_product_edit', args=[self.product.id])

        response = self.client.post(edit_url, {
            'category': self.category.id,
            'name': self.product.name,
            'package_weight': '250g',
            'price': '1500.00',
            'stock_quantity': -10,
            'batch_lot': 'LOT-TEST-001',
            'harvest_grade': 'AGMARK Special',
            'description': 'Description',
            'is_active': True,
        })
        self.assertEqual(response.status_code, 200)  # Re-renders form with errors
        self.product.refresh_from_db()
        self.assertGreaterEqual(self.product.stock_quantity, 0)

    def test_stock_quantity_clamped_to_zero_at_model_level(self):
        """Directly assigning negative stock clamps it to 0 upon save"""
        self.product.stock_quantity = -8
        self.product.save()

        self.product.refresh_from_db()
        self.assertEqual(self.product.stock_quantity, 0)

    def test_admin_dashboard_displays_today_and_monthly_sales_cards(self):
        """Admin dashboard displays Today's Sales and Monthly Sales cards with correct aggregations"""
        from django.urls import reverse
        from django.utils import timezone
        from decimal import Decimal
        from store.models import SpiceOrder

        today = timezone.localdate()

        # 1. Order placed today
        order_today = SpiceOrder.objects.create(
            user=self.customer,
            delivery_address='Estate Way, Idukki',
            total_amount=Decimal('1500.00'),
            payment_method='UPI',
            payment_status='completed',
            order_status='delivered'
        )

        # 2. Order placed earlier this month
        order_earlier_month = SpiceOrder.objects.create(
            user=self.customer,
            delivery_address='Estate Way, Idukki',
            total_amount=Decimal('2500.00'),
            payment_method='Card',
            payment_status='completed',
            order_status='delivered'
        )
        # Set date to the 1st of current month
        earlier_date = timezone.datetime(today.year, today.month, 1, 10, 0, tzinfo=timezone.get_current_timezone())
        SpiceOrder.objects.filter(id=order_earlier_month.id).update(order_date=earlier_date)

        # 3. Order placed last year
        order_last_year = SpiceOrder.objects.create(
            user=self.customer,
            delivery_address='Estate Way, Idukki',
            total_amount=Decimal('5000.00'),
            payment_method='Card',
            payment_status='completed',
            order_status='delivered'
        )
        last_year_date = timezone.datetime(today.year - 1, 1, 1, 10, 0, tzinfo=timezone.get_current_timezone())
        SpiceOrder.objects.filter(id=order_last_year.id).update(order_date=last_year_date)

        self.client.login(username='admin@test.com', password='AdminPass123')
        response = self.client.get(reverse('admin_dashboard'))
        self.assertEqual(response.status_code, 200)

        # Check context
        self.assertEqual(response.context['today_sales'], Decimal('1500.00'))
        self.assertEqual(response.context['today_orders_count'], 1)
        self.assertEqual(response.context['monthly_sales'], Decimal('4000.00'))
        self.assertEqual(response.context['monthly_orders_count'], 2)
        self.assertEqual(response.context['total_revenue'], Decimal('9000.00'))

        # Check rendered HTML
        content = response.content.decode()
        self.assertIn("Today's Sales", content)
        self.assertIn("Monthly Sales", content)
        self.assertIn("Total Revenue", content)

    def test_sold_out_product_cannot_be_added_to_cart(self):
        """Sold out products cannot be added to customer cart"""
        from django.urls import reverse
        from store.models import Cart

        self.product.stock_quantity = 0
        self.product.save()

        self.client.login(username='customer@test.com', password='CustomerPass123')
        add_url = reverse('add_to_cart', args=[self.product.id])

        response = self.client.post(add_url, {'quantity': 1})
        self.assertEqual(response.status_code, 302)

        cart = Cart.objects.filter(user=self.customer).first()
        if cart:
            self.assertEqual(cart.items.count(), 0)

    def test_hidden_product_cannot_be_added_to_cart(self):
        """Hidden products cannot be added to customer cart"""
        from django.urls import reverse
        from store.models import Cart

        self.product.is_active = False
        self.product.save()

        self.client.login(username='customer@test.com', password='CustomerPass123')
        add_url = reverse('add_to_cart', args=[self.product.id])

        response = self.client.post(add_url, {'quantity': 1})
        self.assertEqual(response.status_code, 302)

        cart = Cart.objects.filter(user=self.customer).first()
        if cart:
            self.assertEqual(cart.items.count(), 0)


class LoginFormAgeConditionTests(TestCase):
    def setUp(self):
        from datetime import date
        from store.models import User

        self.today = date.today()
        self.user = User.objects.create(
            email='ageuser@rocklandspices.com',
            username='ageuser@rocklandspices.com',
            full_name='Age Test User',
            role='user'
        )
        self.user.set_password('SecretPass123')
        self.user.save()

    def test_dob_under_25_rejected(self):
        """User below age 25 cannot log in"""
        from datetime import date
        from store.forms import CustomerLoginForm

        # 24 years old (or 20 years old)
        dob = date(self.today.year - 20, self.today.month, self.today.day)
        form = CustomerLoginForm(data={
            'email': 'ageuser@rocklandspices.com',
            'password': 'SecretPass123',
            'date_of_birth': dob.isoformat()
        })
        self.assertFalse(form.is_valid())
        self.assertIn('date_of_birth', form.errors)
        self.assertIn('between 25 and 40', form.errors['date_of_birth'][0])

    def test_dob_over_40_rejected(self):
        """User above age 40 cannot log in"""
        from datetime import date
        from store.forms import CustomerLoginForm

        # 42 years old
        dob = date(self.today.year - 42, self.today.month, self.today.day)
        form = CustomerLoginForm(data={
            'email': 'ageuser@rocklandspices.com',
            'password': 'SecretPass123',
            'date_of_birth': dob.isoformat()
        })
        self.assertFalse(form.is_valid())
        self.assertIn('date_of_birth', form.errors)
        self.assertIn('between 25 and 40', form.errors['date_of_birth'][0])

    def test_dob_age_25_boundary_succeeds(self):
        """User exactly 25 years old can log in"""
        from datetime import date
        from store.forms import CustomerLoginForm

        dob = date(self.today.year - 25, self.today.month, self.today.day)
        form = CustomerLoginForm(data={
            'email': 'ageuser@rocklandspices.com',
            'password': 'SecretPass123',
            'date_of_birth': dob.isoformat()
        })
        self.assertTrue(form.is_valid(), form.errors)

    def test_dob_age_40_boundary_succeeds(self):
        """User exactly 40 years old can log in"""
        from datetime import date
        from store.forms import CustomerLoginForm

        dob = date(self.today.year - 40, self.today.month, self.today.day)
        form = CustomerLoginForm(data={
            'email': 'ageuser@rocklandspices.com',
            'password': 'SecretPass123',
            'date_of_birth': dob.isoformat()
        })
        self.assertTrue(form.is_valid(), form.errors)

    def test_dob_age_30_succeeds(self):
        """User between 25 and 40 (e.g. 30) can log in"""
        from datetime import date
        from store.forms import CustomerLoginForm

        dob = date(self.today.year - 30, self.today.month, self.today.day)
        form = CustomerLoginForm(data={
            'email': 'ageuser@rocklandspices.com',
            'password': 'SecretPass123',
            'date_of_birth': dob.isoformat()
        })
        self.assertTrue(form.is_valid(), form.errors)

    def test_future_dob_rejected(self):
        """Future date of birth is rejected"""
        from datetime import date
        from store.forms import CustomerLoginForm

        dob = date(self.today.year + 1, self.today.month, self.today.day)
        form = CustomerLoginForm(data={
            'email': 'ageuser@rocklandspices.com',
            'password': 'SecretPass123',
            'date_of_birth': dob.isoformat()
        })
        self.assertFalse(form.is_valid())
        self.assertIn('date_of_birth', form.errors)

    def test_login_view_enforces_age_condition(self):
        """Login view rejects user outside 25-40 and logs in user within 25-40"""
        from datetime import date
        from django.urls import reverse

        login_url = reverse('login')

        # 1. Attempt login with age 20 -> should fail
        underage_dob = date(self.today.year - 20, self.today.month, self.today.day)
        response = self.client.post(login_url, {
            'email': 'ageuser@rocklandspices.com',
            'password': 'SecretPass123',
            'date_of_birth': underage_dob.isoformat()
        })
        self.assertEqual(response.status_code, 200)
        self.assertFalse('_auth_user_id' in self.client.session)

        # 2. Attempt login with age 30 -> should succeed and redirect
        valid_dob = date(self.today.year - 30, self.today.month, self.today.day)
        response = self.client.post(login_url, {
            'email': 'ageuser@rocklandspices.com',
            'password': 'SecretPass123',
            'date_of_birth': valid_dob.isoformat()
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue('_auth_user_id' in self.client.session)

    def test_registered_user_with_ineligible_stored_dob_cannot_login(self):
        """User in DB with age outside 25-40 is blocked from logging in"""
        from datetime import date
        from django.urls import reverse

        self.user.date_of_birth = date(self.today.year - 18, self.today.month, self.today.day)
        self.user.save()

        login_url = reverse('login')
        # Even if they submit a valid DOB on form, their registered record blocks them
        valid_dob = date(self.today.year - 30, self.today.month, self.today.day)
        response = self.client.post(login_url, {
            'email': 'ageuser@rocklandspices.com',
            'password': 'SecretPass123',
            'date_of_birth': valid_dob.isoformat()
        })
        self.assertEqual(response.status_code, 200)
        self.assertFalse('_auth_user_id' in self.client.session)

    def test_registered_user_with_mismatched_dob_rejected(self):
        """User logging in with DOB different from their registered DB DOB is rejected"""
        from datetime import date
        from django.urls import reverse

        # Registered as 28 years old
        self.user.date_of_birth = date(self.today.year - 28, self.today.month, self.today.day)
        self.user.save()

        login_url = reverse('login')
        # Logging in with different DOB (e.g. 35 years old)
        different_dob = date(self.today.year - 35, self.today.month, self.today.day)
        response = self.client.post(login_url, {
            'email': 'ageuser@rocklandspices.com',
            'password': 'SecretPass123',
            'date_of_birth': different_dob.isoformat()
        })
        self.assertEqual(response.status_code, 200)
        self.assertFalse('_auth_user_id' in self.client.session)

    def test_registered_eligible_user_logs_in_cleanly(self):
        """Registered user with matching DOB between 25 and 40 logs in smoothly"""
        from datetime import date
        from django.urls import reverse

        dob = date(self.today.year - 28, self.today.month, self.today.day)
        self.user.date_of_birth = dob
        self.user.save()

        login_url = reverse('login')
        response = self.client.post(login_url, {
            'email': 'ageuser@rocklandspices.com',
            'password': 'SecretPass123',
            'date_of_birth': dob.isoformat()
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue('_auth_user_id' in self.client.session)

    def test_admin_login_without_date_of_birth_succeeds(self):
        """Admin rockadmin@gmail.com logs in with rockadmin123456 without Date of Birth"""
        from store.models import User
        from django.urls import reverse

        # Create rockadmin user if not exists
        admin_user, _ = User.objects.get_or_create(
            email='rockadmin@gmail.com',
            defaults={
                'username': 'rockadmin@gmail.com',
                'full_name': 'Rockland Admin',
                'role': 'admin',
                'is_staff': True,
                'is_superuser': True
            }
        )
        admin_user.set_password('rockadmin123456')
        admin_user.role = 'admin'
        admin_user.is_staff = True
        admin_user.is_superuser = True
        admin_user.save()

        login_url = reverse('login')
        response = self.client.post(login_url, {
            'email': 'rockadmin@gmail.com',
            'password': 'rockadmin123456',
            'date_of_birth': ''  # No DOB required for admin
        })
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, reverse('admin_dashboard'))
        self.assertTrue('_auth_user_id' in self.client.session)

    def test_registration_under_25_registers_successfully_but_does_not_auto_login(self):
        """User under 25 registers successfully, but is not automatically logged in"""
        from datetime import date
        from django.urls import reverse

        dob = date(self.today.year - 20, self.today.month, self.today.day)
        reg_url = reverse('register')
        response = self.client.post(reg_url, {
            'full_name': 'Young User',
            'email': 'young_user@example.com',
            'phone_number': '9876543210',
            'date_of_birth': dob.isoformat(),
            'password': 'Password123',
            'confirm_password': 'Password123'
        })
        # Should redirect to login instead of home
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, reverse('login'))
        # Session should NOT have user logged in
        self.assertFalse('_auth_user_id' in self.client.session)
