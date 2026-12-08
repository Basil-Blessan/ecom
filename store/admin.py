from django.contrib import admin
from .models import (
    User, UserAddress, SpiceCategory, SpiceProduct,
    Cart, CartItem, Wishlist, WishlistItem,
    SpiceOrder, OrderItem, ProductReview, CustomerInquiry
)

class UserAddressInline(admin.TabularInline):
    model = UserAddress
    extra = 0

@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'email', 'phone_number', 'date_of_birth', 'role', 'is_staff', 'created_at')
    list_filter = ('role', 'is_staff', 'created_at')
    search_fields = ('full_name', 'email', 'phone_number')
    inlines = [UserAddressInline]

@admin.register(SpiceCategory)
class SpiceCategoryAdmin(admin.ModelAdmin):
    list_display = ('category_name', 'origin_region')
    search_fields = ('category_name', 'origin_region')

@admin.register(SpiceProduct)
class SpiceProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'package_weight', 'price', 'stock_quantity', 'batch_lot', 'harvest_grade', 'is_active')
    list_filter = ('category', 'harvest_grade', 'is_active')
    search_fields = ('name', 'botanical_name', 'batch_lot', 'description')
    list_editable = ('price', 'stock_quantity', 'is_active')

    def has_delete_permission(self, request, obj=None):
        return False

    def get_readonly_fields(self, request, obj=None):
        if obj:  # editing an existing product
            return self.readonly_fields + ('name',)
        return self.readonly_fields

class CartItemInline(admin.TabularInline):
    model = CartItem
    extra = 0

@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ('user', 'created_at', 'updated_at', 'total_items', 'subtotal')
    inlines = [CartItemInline]

class WishlistItemInline(admin.TabularInline):
    model = WishlistItem
    extra = 0

@admin.register(Wishlist)
class WishlistAdmin(admin.ModelAdmin):
    list_display = ('user', 'created_at')
    inlines = [WishlistItemInline]

class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ('product', 'product_name', 'package_weight', 'quantity', 'unit_price')

@admin.register(SpiceOrder)
class SpiceOrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'total_amount', 'payment_method', 'payment_status', 'order_status', 'order_date')
    list_filter = ('order_status', 'payment_status', 'payment_method', 'order_date')
    search_fields = ('id', 'user__full_name', 'user__email', 'delivery_address')
    list_editable = ('order_status', 'payment_status')
    inlines = [OrderItemInline]

@admin.register(ProductReview)
class ProductReviewAdmin(admin.ModelAdmin):
    list_display = ('product', 'user', 'rating', 'created_at')
    list_filter = ('rating', 'created_at')
    search_fields = ('product__name', 'user__full_name', 'review_text')

@admin.register(CustomerInquiry)
class CustomerInquiryAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'subject', 'is_addressed', 'created_at')
    list_filter = ('is_addressed', 'created_at')
    search_fields = ('name', 'email', 'subject', 'message')
