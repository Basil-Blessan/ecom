from django.urls import path
from . import views

urlpatterns = [
    # Storefront
    path('', views.home_view, name='home'),
    path('catalog/', views.catalog_view, name='catalog'),
    path('product/<int:product_id>/', views.product_detail_view, name='product_detail'),
    path('review/<int:review_id>/delete/', views.delete_review_view, name='delete_review'),
    path('cart/', views.cart_view, name='cart'),
    path('cart/add/<int:product_id>/', views.add_to_cart_view, name='add_to_cart'),
    path('cart/update/<int:item_id>/', views.update_cart_item_view, name='update_cart_item'),
    path('wishlist/', views.wishlist_view, name='wishlist'),
    path('wishlist/toggle/<int:product_id>/', views.toggle_wishlist_view, name='toggle_wishlist'),
    path('checkout/', views.checkout_view, name='checkout'),
    path('order/<int:order_id>/confirmation/', views.order_confirmation_view, name='order_confirmation'),
    path('order/<int:order_id>/tracking/', views.order_tracking_view, name='order_tracking'),
    path('account/', views.account_view, name='account'),
    path('account/address/delete/<int:address_id>/', views.address_delete_view, name='address_delete'),
    path('account/address/default/<int:address_id>/', views.address_set_default_view, name='address_set_default'),
    
    # Auth
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    # Estate Admin Management
    path('estate-admin/', views.admin_dashboard_view, name='admin_dashboard'),
    path('estate-admin/orders/', views.admin_orders_view, name='admin_orders'),
    path('estate-admin/products/', views.admin_products_view, name='admin_products'),
    path('estate-admin/products/add/', views.admin_product_add_view, name='admin_product_add'),
    path('estate-admin/products/edit/<int:product_id>/', views.admin_product_edit_view, name='admin_product_edit'),
    path('estate-admin/products/toggle-visibility/<int:product_id>/', views.admin_product_toggle_visibility_view, name='admin_product_toggle_visibility'),
    path('estate-admin/products/mark-sold-out/<int:product_id>/', views.admin_product_mark_sold_out_view, name='admin_product_mark_sold_out'),
    path('estate-admin/products/delete/<int:product_id>/', views.admin_product_delete_view, name='admin_product_delete'),
    path('estate-admin/inquiries/', views.admin_inquiries_view, name='admin_inquiries'),
]
