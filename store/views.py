from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.db.models import Q, Sum, Count, Avg
from django.http import JsonResponse
from decimal import Decimal
from datetime import date

from .models import (
    User, UserAddress, SpiceCategory, SpiceProduct,
    Cart, CartItem, Wishlist, WishlistItem,
    SpiceOrder, OrderItem, ProductReview, CustomerInquiry
)
from .forms import (
    CustomerRegistrationForm, CustomerLoginForm,
    UserAddressForm, ProductReviewForm, CustomerInquiryForm,
    SpiceProductForm
)

def is_admin_check(user):
    return user.is_authenticated and (user.role == 'admin' or user.is_staff or user.is_superuser)

# -------------------------------------------------------------
# PUBLIC STOREFRONT VIEWS
# -------------------------------------------------------------

def home_view(request):
    emblem = SpiceProduct.objects.filter(
        Q(name__iexact='Cardamom') | Q(name__icontains='Cardamom'),
        is_active=True
    ).first()
    featured_products = SpiceProduct.objects.filter(is_active=True)[:6]
    if not emblem and featured_products.exists():
        emblem = featured_products.first()

    categories = SpiceCategory.objects.all()
    recent_reviews = ProductReview.objects.select_related('user', 'product').order_by('-created_at')[:4]
    
    inquiry_form = CustomerInquiryForm()
    if request.method == 'POST' and 'inquiry_submit' in request.POST:
        inquiry_form = CustomerInquiryForm(request.POST)
        if inquiry_form.is_valid():
            inquiry_form.save()
            messages.success(request, "Thank you for reaching out! Your message has been sent to our Idukki estate team. We will get back to you shortly.")
            return redirect('home')

    context = {
        'emblem': emblem,
        'featured_products': featured_products,
        'categories': categories,
        'recent_reviews': recent_reviews,
        'inquiry_form': inquiry_form,
    }
    return render(request, 'store/home.html', context)


def catalog_view(request):
    products = SpiceProduct.objects.filter(is_active=True)
    categories = SpiceCategory.objects.all().order_by('id')
    regions = SpiceCategory.objects.values_list('origin_region', flat=True).distinct()

    q = request.GET.get('q', '').strip()
    category_id = request.GET.get('category', '').strip()
    selected_region = request.GET.get('region', '').strip()
    sort_by = request.GET.get('sort', 'newest')

    if q:
        products = products.filter(
            Q(name__icontains=q) |
            Q(botanical_name__icontains=q) |
            Q(description__icontains=q) |
            Q(batch_lot__icontains=q) |
            Q(category__category_name__icontains=q) |
            Q(category__origin_region__icontains=q)
        )

    if category_id:
        products = products.filter(category_id=category_id)
    elif selected_region:
        products = products.filter(
            Q(category__origin_region__iexact=selected_region) |
            Q(category__category_name__iexact=selected_region)
        )

    if sort_by == 'price_asc':
        products = products.order_by('price')
    elif sort_by == 'price_desc':
        products = products.order_by('-price')
    else:
        products = products.order_by('-created_at')

    context = {
        'products': products,
        'categories': categories,
        'regions': regions,
        'q': q,
        'selected_category': category_id,
        'selected_region': selected_region,
        'sort_by': sort_by,
        'total_count': products.count(),
    }
    return render(request, 'store/catalog.html', context)


def product_detail_view(request, product_id):
    product = get_object_or_404(SpiceProduct, id=product_id, is_active=True)
    reviews = product.reviews.select_related('user').order_by('-created_at')
    related_products = SpiceProduct.objects.filter(category=product.category, is_active=True).exclude(id=product.id)[:3]
    
    # Check if user has purchased this specific product
    has_purchased = False
    user_review = None
    if request.user.is_authenticated:
        has_purchased = OrderItem.objects.filter(
            order__user=request.user,
            product=product
        ).exclude(order__order_status='cancelled').exists()
        user_review = product.reviews.filter(user=request.user).first()

    review_form = ProductReviewForm()
    if request.method == 'POST' and 'submit_review' in request.POST:
        if not request.user.is_authenticated:
            messages.warning(request, "Please log in to submit a review.")
            return redirect('login')

        if not has_purchased:
            messages.error(request, "Only customers who have purchased this product can leave a review.")
            return redirect('product_detail', product_id=product.id)

        if user_review:
            messages.info(request, "You have already reviewed this product. You can delete your existing review below if you would like to write a new one.")
            return redirect('product_detail', product_id=product.id)

        review_form = ProductReviewForm(request.POST)
        if review_form.is_valid():
            review = review_form.save(commit=False)
            review.user = request.user
            review.product = product
            review.save()
            messages.success(request, "Thank you! Your product review has been submitted.")
            return redirect('product_detail', product_id=product.id)

    context = {
        'product': product,
        'reviews': reviews,
        'related_products': related_products,
        'review_form': review_form,
        'has_purchased': has_purchased,
        'user_review': user_review,
    }
    return render(request, 'store/product_detail.html', context)


@login_required
def delete_review_view(request, review_id):
    review = get_object_or_404(ProductReview, id=review_id)
    product_id = review.product.id

    if review.user != request.user and not request.user.is_admin_user:
        messages.error(request, "Permission Denied: You can only remove your own review.")
        return redirect('product_detail', product_id=product_id)

    if request.method == 'POST':
        review.delete()
        messages.success(request, "Your culinary evaluation has been successfully removed.")
    else:
        messages.warning(request, "Invalid request method.")

    return redirect('product_detail', product_id=product_id)


# -------------------------------------------------------------
# CART & WISHLIST VIEWS
# -------------------------------------------------------------

@login_required
def cart_view(request):
    cart, _ = Cart.objects.get_or_create(user=request.user)
    items = cart.items.select_related('product').all()
    
    context = {
        'cart': cart,
        'items': items,
    }
    return render(request, 'store/cart.html', context)


@login_required
def add_to_cart_view(request, product_id):
    product = get_object_or_404(SpiceProduct, id=product_id)
    next_url = request.POST.get('next') or request.META.get('HTTP_REFERER') or 'cart'

    if not product.is_active:
        messages.error(request, f"'{product.name}' is currently unavailable.")
        return redirect(next_url)

    if product.stock_quantity <= 0:
        messages.error(request, f"Sorry, '{product.name}' is currently sold out.")
        return redirect(next_url)

    cart, _ = Cart.objects.get_or_create(user=request.user)
    
    selected_weight = request.POST.get('selected_weight', product.package_weight)
    try:
        quantity = int(request.POST.get('quantity', 1))
        if quantity <= 0:
            quantity = 1
    except ValueError:
        quantity = 1

    cart_item, created = CartItem.objects.get_or_create(
        cart=cart,
        product=product,
        defaults={'selected_weight': selected_weight, 'quantity': quantity}
    )
    if not created:
        cart_item.quantity += quantity
        cart_item.selected_weight = selected_weight
        cart_item.save()

    messages.success(request, f"Added {quantity}x {product.name} ({selected_weight}) to your Harvest Basket.")
    return redirect(next_url)


@login_required
def update_cart_item_view(request, item_id):
    cart = get_object_or_404(Cart, user=request.user)
    item = get_object_or_404(CartItem, id=item_id, cart=cart)
    action = request.POST.get('action')

    if action == 'increase':
        item.quantity += 1
        item.save()
    elif action == 'decrease':
        if item.quantity > 1:
            item.quantity -= 1
            item.save()
        else:
            item.delete()
            messages.info(request, f"Removed {item.product.name} from your Harvest Basket.")
    elif action == 'remove':
        item.delete()
        messages.info(request, f"Removed {item.product.name} from your Harvest Basket.")

    return redirect('cart')


@login_required
def wishlist_view(request):
    wishlist, _ = Wishlist.objects.get_or_create(user=request.user)
    items = wishlist.items.select_related('product').all()
    return render(request, 'store/wishlist.html', {'wishlist': wishlist, 'items': items})


@login_required
def toggle_wishlist_view(request, product_id):
    product = get_object_or_404(SpiceProduct, id=product_id)
    wishlist, _ = Wishlist.objects.get_or_create(user=request.user)
    item = WishlistItem.objects.filter(wishlist=wishlist, product=product).first()

    if item:
        item.delete()
        messages.info(request, f"Removed {product.name} from your Wishlist.")
    else:
        WishlistItem.objects.create(wishlist=wishlist, product=product)
        messages.success(request, f"Saved {product.name} to your Wishlist.")

    next_url = request.META.get('HTTP_REFERER') or 'catalog'
    return redirect(next_url)


# -------------------------------------------------------------
# CHECKOUT & ORDER SETTLEMENT
# -------------------------------------------------------------

@login_required
def checkout_view(request):
    cart, _ = Cart.objects.get_or_create(user=request.user)
    cart_items = cart.items.select_related('product').all()

    if not cart_items.exists():
        messages.warning(request, "Your harvest basket is empty. Please select spices before checking out.")
        return redirect('catalog')

    user_addresses = request.user.addresses.all()
    default_address = user_addresses.filter(is_default=True).first() or user_addresses.first()

    address_form = UserAddressForm()

    if request.method == 'POST':
        address_id = request.POST.get('selected_address_id')
        payment_method = request.POST.get('payment_method', 'UPI')
        
        final_delivery_address = ""

        if address_id and address_id != 'new':
            address_obj = get_object_or_404(UserAddress, id=address_id, user=request.user)
            final_delivery_address = f"{address_obj.address} - PIN: {address_obj.pincode}"
        else:
            new_address_text = request.POST.get('new_address', '').strip()
            new_pincode = request.POST.get('new_pincode', '').strip()
            if not new_address_text or not new_pincode:
                messages.error(request, "Please enter a valid shipping address and postal PIN code.")
                return redirect('checkout')
            
            save_address = UserAddress.objects.create(
                user=request.user,
                address=new_address_text,
                pincode=new_pincode,
                is_default=(user_addresses.count() == 0)
            )
            final_delivery_address = f"{save_address.address} - PIN: {save_address.pincode}"

        for c_item in cart_items:
            if not c_item.product.is_active:
                messages.error(request, f"'{c_item.product.name}' is currently unavailable. Please remove it from your basket to proceed.")
                return redirect('cart')
            if c_item.product.stock_quantity <= 0:
                messages.error(request, f"'{c_item.product.name}' is currently sold out. Please remove it from your basket to proceed.")
                return redirect('cart')
            if c_item.product.stock_quantity < c_item.quantity:
                messages.error(request, f"Only {c_item.product.stock_quantity} units available for '{c_item.product.name}'. Please update quantity in your basket.")
                return redirect('cart')

        total_amount = cart.grand_total

        payment_status = 'completed' if payment_method in ['UPI', 'Card'] else 'pending'
        order = SpiceOrder.objects.create(
            user=request.user,
            delivery_address=final_delivery_address,
            total_amount=total_amount,
            payment_method=payment_method,
            payment_status=payment_status,
            order_status='pending'
        )

        for c_item in cart_items:
            OrderItem.objects.create(
                order=order,
                product=c_item.product,
                product_name=c_item.product.name,
                package_weight=c_item.selected_weight,
                quantity=c_item.quantity,
                unit_price=c_item.unit_price
            )
            if c_item.product.stock_quantity >= c_item.quantity:
                c_item.product.stock_quantity -= c_item.quantity
            else:
                c_item.product.stock_quantity = 0
            c_item.product.save()

        cart.items.all().delete()

        messages.success(request, f"Order #{order.id:05d} placed successfully! Thank you for supporting our highland growers.")
        return redirect('order_confirmation', order_id=order.id)

    context = {
        'cart': cart,
        'cart_items': cart_items,
        'user_addresses': user_addresses,
        'default_address': default_address,
        'address_form': address_form,
    }
    return render(request, 'store/checkout.html', context)


@login_required
def order_confirmation_view(request, order_id):
    order = get_object_or_404(SpiceOrder, id=order_id, user=request.user)
    items = order.items.all()
    return render(request, 'store/order_confirmation.html', {'order': order, 'items': items})


def order_tracking_view(request, order_id):
    if request.user.is_authenticated and not request.user.is_admin_user:
        order = get_object_or_404(SpiceOrder, id=order_id, user=request.user)
    else:
        order = get_object_or_404(SpiceOrder, id=order_id)
    items = order.items.all()
    return render(request, 'store/order_tracking.html', {'order': order, 'items': items})


# -------------------------------------------------------------
# CUSTOMER ACCOUNT & AUTHENTICATION VIEWS
# -------------------------------------------------------------

@login_required
def account_view(request):
    orders = request.user.orders.prefetch_related('items').all()
    addresses = request.user.addresses.all()
    address_form = UserAddressForm()

    if request.method == 'POST' and 'add_address' in request.POST:
        address_form = UserAddressForm(request.POST)
        if address_form.is_valid():
            addr = address_form.save(commit=False)
            addr.user = request.user
            addr.save()
            messages.success(request, "Delivery location added to your address ledger.")
            return redirect('account')

    context = {
        'orders': orders,
        'addresses': addresses,
        'address_form': address_form,
    }
    return render(request, 'store/account.html', context)


@login_required
def address_delete_view(request, address_id):
    address = get_object_or_404(UserAddress, id=address_id, user=request.user)
    address.delete()
    messages.info(request, "Delivery address removed.")
    return redirect('account')


@login_required
def address_set_default_view(request, address_id):
    address = get_object_or_404(UserAddress, id=address_id, user=request.user)
    address.is_default = True
    address.save()
    messages.success(request, "Default shipping destination updated.")
    return redirect('account')


def register_view(request):
    if request.user.is_authenticated:
        return redirect('home')
    if request.method == 'POST':
        form = CustomerRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            today = date.today()
            user_age = None
            if user.date_of_birth:
                user_age = today.year - user.date_of_birth.year - ((today.month, today.day) < (user.date_of_birth.month, user.date_of_birth.day))

            if user_age is not None and (25 <= user_age <= 40):
                login(request, user)
                messages.success(request, f"Welcome to Rockland Spices, {user.full_name}! Your account has been established.")
                return redirect('home')
            else:
                messages.info(
                    request,
                    f"Account created successfully for {user.full_name}! Please note that website sign-in is restricted to users aged 25 to 40."
                )
                return redirect('login')
        else:
            messages.error(request, "Please correct the highlighted errors in the registration form below.")
    else:
        form = CustomerRegistrationForm()
    return render(request, 'store/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        if request.user.is_admin_user:
            return redirect('admin_dashboard')
        return redirect('home')
        
    form = CustomerLoginForm()
    if request.method == 'POST':
        form = CustomerLoginForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']
            password = form.cleaned_data['password']
            dob = form.cleaned_data.get('date_of_birth')
            user = authenticate(request, username=email, password=password)
            if user is not None:
                # Requirement 4: Ensure only eligible registered users (25–40) can log in
                if not user.is_admin_user:
                    today = date.today()
                    if user.date_of_birth:
                        reg_age = today.year - user.date_of_birth.year - ((today.month, today.day) < (user.date_of_birth.month, user.date_of_birth.day))
                        if reg_age < 25 or reg_age > 40:
                            messages.error(request, f"Access Denied: Your registered age ({reg_age} years) is outside the eligible 25–40 age criteria.")
                            return render(request, 'store/login.html', {'form': form})
                        if dob and user.date_of_birth != dob:
                            messages.error(request, "Access Denied: The date of birth provided does not match your registered account records.")
                            return render(request, 'store/login.html', {'form': form})
                    elif dob:
                        user.date_of_birth = dob
                        user.save(update_fields=['date_of_birth'])

                login(request, user)
                messages.success(request, f"Welcome back, {user.full_name}!")
                next_url = request.GET.get('next')
                if next_url:
                    return redirect(next_url)
                if user.is_admin_user:
                    return redirect('admin_dashboard')
                return redirect('home')
            else:
                messages.error(request, "Invalid credentials. Please verify email and password.")
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, error)
    return render(request, 'store/login.html', {'form': form})


def logout_view(request):
    logout(request)
    messages.info(request, "You have been securely signed out.")
    return redirect('home')


# -------------------------------------------------------------
# ESTATE OPERATIONS / ADMINISTRATIVE VIEWS
# -------------------------------------------------------------

@user_passes_test(is_admin_check, login_url='login')
def admin_dashboard_view(request):
    from django.utils import timezone
    today = timezone.localdate()
    current_month_name = today.strftime('%B %Y')

    completed_orders = SpiceOrder.objects.filter(payment_status='completed')

    # Total Revenue (All time)
    total_revenue = completed_orders.aggregate(Sum('total_amount'))['total_amount__sum'] or Decimal('0.00')

    # Today's Sales
    today_orders = completed_orders.filter(order_date__date=today)
    today_sales = today_orders.aggregate(Sum('total_amount'))['total_amount__sum'] or Decimal('0.00')
    today_orders_count = today_orders.count()

    # Monthly Sales (Current month)
    monthly_orders = completed_orders.filter(order_date__year=today.year, order_date__month=today.month)
    monthly_sales = monthly_orders.aggregate(Sum('total_amount'))['total_amount__sum'] or Decimal('0.00')
    monthly_orders_count = monthly_orders.count()

    active_orders_count = SpiceOrder.objects.filter(order_status__in=['pending', 'packed', 'shipped']).count()
    low_stock_products = SpiceProduct.objects.filter(stock_quantity__lte=15)
    total_products_count = SpiceProduct.objects.count()
    total_customers_count = User.objects.filter(role='user').count()
    
    recent_orders = SpiceOrder.objects.select_related('user').prefetch_related('items').order_by('-order_date')[:6]
    inventory_table = SpiceProduct.objects.select_related('category').order_by('stock_quantity')[:8]

    context = {
        'total_revenue': total_revenue,
        'today_sales': today_sales,
        'today_orders_count': today_orders_count,
        'monthly_sales': monthly_sales,
        'monthly_orders_count': monthly_orders_count,
        'current_month_name': current_month_name,
        'active_orders_count': active_orders_count,
        'low_stock_count': low_stock_products.count(),
        'total_products_count': total_products_count,
        'total_customers_count': total_customers_count,
        'recent_orders': recent_orders,
        'inventory_table': inventory_table,
    }
    return render(request, 'admin/dashboard.html', context)


@user_passes_test(is_admin_check, login_url='login')
def admin_orders_view(request):
    orders = SpiceOrder.objects.select_related('user').prefetch_related('items').all()
    status_filter = request.GET.get('status', '')
    if status_filter:
        orders = orders.filter(order_status=status_filter)

    if request.method == 'POST':
        order_id = request.POST.get('order_id')
        new_status = request.POST.get('order_status')
        new_payment = request.POST.get('payment_status')
        
        target_order = get_object_or_404(SpiceOrder, id=order_id)
        if new_status:
            target_order.order_status = new_status
        if new_payment:
            target_order.payment_status = new_payment
        target_order.save()
        messages.success(request, f"Order #{target_order.id:05d} status updated to '{target_order.get_order_status_display()}'.")
        return redirect('admin_orders')

    return render(request, 'admin/orders.html', {'orders': orders, 'status_filter': status_filter})


@user_passes_test(is_admin_check, login_url='login')
def admin_products_view(request):
    products = SpiceProduct.objects.select_related('category').order_by('category', 'name')
    
    if request.method == 'POST':
        product_id = request.POST.get('product_id')
        prod = get_object_or_404(SpiceProduct, id=product_id)

        if 'adjust_stock' in request.POST:
            delta = int(request.POST.get('delta', 0))
            prod.stock_quantity = max(0, prod.stock_quantity + delta)
            prod.save()
            messages.success(request, f"Updated stock for '{prod.name}': {prod.stock_quantity} units.")
            return redirect('admin_products')

        elif 'toggle_visibility' in request.POST:
            prod.is_active = not prod.is_active
            prod.save()
            status_text = "visible to customers" if prod.is_active else "hidden from store"
            messages.success(request, f"Product '{prod.name}' is now {status_text}.")
            return redirect('admin_products')

        elif 'mark_sold_out' in request.POST:
            prod.stock_quantity = 0
            prod.save()
            messages.warning(request, f"Product '{prod.name}' marked as Sold Out (0 units).")
            return redirect('admin_products')

        elif 'restock' in request.POST:
            qty = int(request.POST.get('quantity', 25))
            prod.stock_quantity = max(0, qty)
            prod.save()
            messages.success(request, f"Product '{prod.name}' restocked with {prod.stock_quantity} units.")
            return redirect('admin_products')

    visible_count = products.filter(is_active=True).count()
    hidden_count = products.filter(is_active=False).count()
    sold_out_count = products.filter(stock_quantity=0).count()

    context = {
        'products': products,
        'visible_count': visible_count,
        'hidden_count': hidden_count,
        'sold_out_count': sold_out_count,
    }
    return render(request, 'admin/products.html', context)


@user_passes_test(is_admin_check, login_url='login')
def admin_product_add_view(request):
    if request.method == 'POST':
        form = SpiceProductForm(request.POST)
        if form.is_valid():
            product = form.save()
            messages.success(request, f"Product '{product.name}' has been added successfully.")
            return redirect('admin_products')
    else:
        form = SpiceProductForm()
    return render(request, 'admin/product_form.html', {'form': form, 'title': 'Add Product'})


@user_passes_test(is_admin_check, login_url='login')
def admin_product_edit_view(request, product_id):
    product = get_object_or_404(SpiceProduct, id=product_id)
    if request.method == 'POST':
        form = SpiceProductForm(request.POST, instance=product)
        if form.is_valid():
            form.save()
            messages.success(request, f"Product '{product.name}' has been updated successfully.")
            return redirect('admin_products')
    else:
        form = SpiceProductForm(instance=product)
    return render(request, 'admin/product_form.html', {'form': form, 'product': product, 'title': f'Update Product: {product.name}'})


@user_passes_test(is_admin_check, login_url='login')
def admin_product_toggle_visibility_view(request, product_id):
    prod = get_object_or_404(SpiceProduct, id=product_id)
    if request.method == 'POST':
        prod.is_active = not prod.is_active
        prod.save()
        status_text = "visible to customers" if prod.is_active else "hidden from store"
        messages.success(request, f"Product '{prod.name}' is now {status_text}.")
    return redirect('admin_products')


@user_passes_test(is_admin_check, login_url='login')
def admin_product_mark_sold_out_view(request, product_id):
    prod = get_object_or_404(SpiceProduct, id=product_id)
    if request.method == 'POST':
        prod.stock_quantity = 0
        prod.save()
        messages.warning(request, f"Product '{prod.name}' has been marked as Sold Out.")
    return redirect('admin_products')


@user_passes_test(is_admin_check, login_url='login')
def admin_product_delete_view(request, product_id):
    product = get_object_or_404(SpiceProduct, id=product_id)
    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'hide':
            product.is_active = False
            product.save()
            messages.success(request, f"Product '{product.name}' has been hidden from the store.")
            return redirect('admin_products')
        elif action == 'sold_out':
            product.stock_quantity = 0
            product.save()
            messages.warning(request, f"Product '{product.name}' has been marked as Sold Out.")
            return redirect('admin_products')

    messages.warning(
        request,
        f"Product deletion is permanently disabled to maintain customer order history integrity. "
        f"You can hide '{product.name}' or mark it as Sold Out instead."
    )
    return redirect('admin_products')


@user_passes_test(is_admin_check, login_url='login')
def admin_inquiries_view(request):
    inquiries = CustomerInquiry.objects.order_by('-created_at')
    if request.method == 'POST':
        inq_id = request.POST.get('inquiry_id')
        inq = get_object_or_404(CustomerInquiry, id=inq_id)
        inq.is_addressed = not inq.is_addressed
        inq.save()
        messages.success(request, f"Inquiry status from {inq.name} toggled.")
        return redirect('admin_inquiries')

    return render(request, 'admin/inquiries.html', {'inquiries': inquiries})
