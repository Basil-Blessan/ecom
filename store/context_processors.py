from .models import Cart, Wishlist

def cart_and_wishlist_counts(request):
    cart_count = 0
    wishlist_count = 0
    wishlist_product_ids = set()
    if request.user.is_authenticated:
        try:
            cart = Cart.objects.filter(user=request.user).first()
            if cart:
                cart_count = cart.items.count()
            wishlist = Wishlist.objects.filter(user=request.user).first()
            if wishlist:
                wishlist_count = wishlist.items.count()
                wishlist_product_ids = set(wishlist.items.values_list('product_id', flat=True))
        except Exception:
            pass
    return {
        'nav_cart_count': cart_count,
        'nav_wishlist_count': wishlist_count,
        'wishlist_product_ids': wishlist_product_ids,
    }

