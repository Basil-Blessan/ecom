from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone
from django.core.validators import MinValueValidator
from decimal import Decimal

# 1. Users Table (Core Auth & Roles)
class User(AbstractUser):
    ROLE_CHOICES = (
        ('admin', 'Administrator'),
        ('user', 'Customer'),
    )
    full_name = models.CharField(max_length=255)
    email = models.EmailField(unique=True)
    phone_number = models.CharField(max_length=20, blank=True, null=True)
    date_of_birth = models.DateField(blank=True, null=True)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='user')
    created_at = models.DateTimeField(auto_now_add=True)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username', 'full_name']

    class Meta:
        db_table = 'users'
        verbose_name = 'User'
        verbose_name_plural = 'Users'

    def __str__(self):
        return f"{self.full_name} ({self.email})"

    @property
    def is_admin_user(self):
        return self.role == 'admin' or self.is_superuser or self.is_staff

    def save(self, *args, **kwargs):
        if not self.username:
            self.username = self.email
        if self.role == 'admin':
            self.is_staff = True
        super().save(*args, **kwargs)


# 2. User Shipping Addresses Table
class UserAddress(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='addresses')
    address = models.TextField()
    pincode = models.CharField(max_length=10)
    is_default = models.BooleanField(default=False)

    class Meta:
        db_table = 'user_addresses'
        verbose_name = 'User Shipping Address'
        verbose_name_plural = 'User Shipping Addresses'

    def __str__(self):
        return f"{self.user.full_name} - {self.pincode}"

    def save(self, *args, **kwargs):
        if self.is_default:
            UserAddress.objects.filter(user=self.user, is_default=True).exclude(pk=self.pk).update(is_default=False)
        super().save(*args, **kwargs)


# 3. Spice Categories Table
class SpiceCategory(models.Model):
    category_name = models.CharField(max_length=100, unique=True)
    origin_region = models.CharField(max_length=100)
    description = models.TextField(blank=True, null=True)

    class Meta:
        db_table = 'spice_categories'
        verbose_name = 'Spice Category'
        verbose_name_plural = 'Spice Categories'

    def __str__(self):
        if self.category_name == self.origin_region:
            return self.category_name
        return f"{self.category_name} ({self.origin_region})"


# 4. Spice Products Table
class SpiceProduct(models.Model):
    category = models.ForeignKey(SpiceCategory, on_delete=models.CASCADE, related_name='products')
    name = models.CharField(max_length=255)
    botanical_name = models.CharField(max_length=255, blank=True, null=True)
    package_weight = models.CharField(max_length=50, default='250g')
    price = models.DecimalField(max_digits=10, decimal_places=2)
    stock_quantity = models.PositiveIntegerField(
        default=0,
        validators=[MinValueValidator(0)],
        help_text="Stock quantity in inventory (minimum 0)."
    )
    batch_lot = models.CharField(max_length=100, blank=True, default='LOT #IDK-2025-WINTER')
    harvest_grade = models.CharField(max_length=100, blank=True, default='AGMARK Grade Special')
    piperine_percent = models.CharField(max_length=50, blank=True, default='7.8% Volatiles')
    altitude = models.CharField(max_length=50, blank=True, default='1,240m')
    curing_time = models.CharField(max_length=50, blank=True, default='48 Hrs')
    description = models.TextField()
    image_url = models.URLField(max_length=1000, blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'spice_products'
        verbose_name = 'Spice Product'
        verbose_name_plural = 'Spice Products'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.name} - {self.package_weight} (?{self.price})"

    @property
    def is_in_stock(self):
        return self.stock_quantity > 0

    @property
    def is_sold_out(self):
        return self.stock_quantity <= 0

    @property
    def average_rating(self):
        reviews = self.reviews.all()
        if reviews.exists():
            avg = sum(r.rating for r in reviews) / reviews.count()
            return round(avg, 1)
        return 5.0

    @property
    def review_count(self):
        return self.reviews.count()

    def delete(self, *args, **kwargs):
        raise PermissionError(
            "Spice products cannot be deleted to preserve order history and referential integrity. "
            "Please deactivate the product (hide) or set stock quantity to 0 (sold out) instead."
        )

    def clean(self):
        super().clean()
        if self.stock_quantity is not None and self.stock_quantity < 0:
            from django.core.exceptions import ValidationError
            raise ValidationError({'stock_quantity': 'Stock quantity cannot be less than 0.'})
        if self.pk:
            orig = SpiceProduct.objects.filter(pk=self.pk).values_list('name', flat=True).first()
            if orig is not None and self.name != orig:
                from django.core.exceptions import ValidationError
                raise ValidationError({'name': 'Product name cannot be edited once created.'})

    def save(self, *args, **kwargs):
        if self.stock_quantity is not None and self.stock_quantity < 0:
            self.stock_quantity = 0
        if self.pk:
            orig_name = SpiceProduct.objects.filter(pk=self.pk).values_list('name', flat=True).first()
            if orig_name is not None and self.name != orig_name:
                self.name = orig_name
        super().save(*args, **kwargs)


# 5. Carts Table (Parent Container)
class Cart(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='cart')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'carts'
        verbose_name = 'Cart'
        verbose_name_plural = 'Carts'

    def __str__(self):
        return f"Cart for {self.user.email}"

    @property
    def subtotal(self):
        return sum(item.line_total for item in self.items.all())

    @property
    def total_items(self):
        return sum(item.quantity for item in self.items.all())

    @property
    def shipping_fee(self):
        # Free delivery over ?1,999
        if self.subtotal >= Decimal('1999.00') or self.subtotal == 0:
            return Decimal('0.00')
        return Decimal('120.00')

    @property
    def grand_total(self):
        return self.subtotal + self.shipping_fee


# 6. Cart Items Table (Line Items)
class CartItem(models.Model):
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(SpiceProduct, on_delete=models.CASCADE)
    selected_weight = models.CharField(max_length=50, default='250g')
    quantity = models.PositiveIntegerField(default=1)
    added_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'cart_items'
        unique_together = ('cart', 'product')
        verbose_name = 'Cart Line Item'
        verbose_name_plural = 'Cart Line Items'

    def __str__(self):
        return f"{self.quantity}x {self.product.name} ({self.selected_weight})"

    @property
    def unit_price(self):
        base_price = self.product.price
        if self.selected_weight == '500g':
            return base_price * Decimal('1.85')
        elif self.selected_weight == '1kg':
            return base_price * Decimal('3.50')
        return base_price

    @property
    def line_total(self):
        return self.unit_price * self.quantity


# 7. Wishlists Table (Parent Container)
class Wishlist(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='wishlist')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'wishlists'
        verbose_name = 'Wishlist'
        verbose_name_plural = 'Wishlists'

    def __str__(self):
        return f"Wishlist for {self.user.email}"


# 8. Wishlist Items Table (Line Items)
class WishlistItem(models.Model):
    wishlist = models.ForeignKey(Wishlist, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(SpiceProduct, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'wishlist_items'
        unique_together = ('wishlist', 'product')
        verbose_name = 'Wishlist Item'
        verbose_name_plural = 'Wishlist Items'

    def __str__(self):
        return f"{self.wishlist.user.email} -> {self.product.name}"


# 9. Spice Orders Table
class SpiceOrder(models.Model):
    PAYMENT_METHOD_CHOICES = (
        ('UPI', 'UPI / QR Escrow'),
        ('Card', 'Credit / Debit Card'),
        ('COD', 'Cash on Delivery'),
    )
    PAYMENT_STATUS_CHOICES = (
        ('pending', 'Pending Verification'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
    )
    ORDER_STATUS_CHOICES = (
        ('pending', 'Pending Packaging'),
        ('packed', 'Packed in Nitrogen Canisters'),
        ('shipped', 'Shipped via Express Courier'),
        ('delivered', 'Delivered'),
        ('cancelled', 'Cancelled'),
    )

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='orders')
    delivery_address = models.TextField()
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHOD_CHOICES, default='UPI')
    payment_status = models.CharField(max_length=20, choices=PAYMENT_STATUS_CHOICES, default='pending')
    order_status = models.CharField(max_length=20, choices=ORDER_STATUS_CHOICES, default='pending')
    order_date = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'spice_orders'
        verbose_name = 'Spice Order'
        verbose_name_plural = 'Spice Orders'
        ordering = ['-order_date']

    def __str__(self):
        return f"Order #{self.id:05d} - {self.user.full_name} (?{self.total_amount})"

    @property
    def status_step(self):
        mapping = {'pending': 1, 'packed': 2, 'shipped': 3, 'delivered': 4, 'cancelled': 0}
        return mapping.get(self.order_status, 1)


# 10. Order Items Table
class OrderItem(models.Model):
    order = models.ForeignKey(SpiceOrder, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(SpiceProduct, on_delete=models.SET_NULL, null=True, blank=True)
    product_name = models.CharField(max_length=255, blank=True)
    package_weight = models.CharField(max_length=50, default='250g')
    quantity = models.PositiveIntegerField(default=1)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        db_table = 'order_items'
        verbose_name = 'Order Line Item'
        verbose_name_plural = 'Order Line Items'

    def __str__(self):
        return f"{self.quantity}x {self.product_name or (self.product.name if self.product else 'Unknown')} @ ?{self.unit_price}"

    @property
    def line_total(self):
        return self.unit_price * self.quantity


# 11. Product Reviews Table
class ProductReview(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reviews')
    product = models.ForeignKey(SpiceProduct, on_delete=models.CASCADE, related_name='reviews')
    rating = models.PositiveSmallIntegerField(default=5)  # 1 to 5
    review_text = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'product_reviews'
        verbose_name = 'Product Review'
        verbose_name_plural = 'Product Reviews'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.rating}? by {self.user.full_name} for {self.product.name}"


# Auxiliary: Direct Customer Inquiries Table (Section 3.12 of SRS)
class CustomerInquiry(models.Model):
    name = models.CharField(max_length=255)
    email = models.EmailField()
    phone = models.CharField(max_length=50, blank=True, null=True)
    subject = models.CharField(max_length=255)
    message = models.TextField()
    is_addressed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'customer_inquiries'
        verbose_name = 'Customer Inquiry'
        verbose_name_plural = 'Customer Inquiries'
        ordering = ['-created_at']

    def __str__(self):
        return f"Inquiry from {self.name}: {self.subject}"
