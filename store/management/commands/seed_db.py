from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from decimal import Decimal
from store.models import (
    User, UserAddress, SpiceCategory, SpiceProduct,
    Cart, CartItem, Wishlist, WishlistItem,
    SpiceOrder, OrderItem, ProductReview, CustomerInquiry
)

class Command(BaseCommand):
    help = 'Seeds database with authentic Rockland Spices estate products, users, orders, and 3NF relational data'

    def handle(self, *args, **options):
        self.stdout.write(self.style.NOTICE("Commencing Rockland Spices database seeding..."))

        # 1. Users
        admin_user, _ = User.objects.get_or_create(
            email='rockadmin@gmail.com',
            defaults={
                'username': 'rockadmin@gmail.com',
                'full_name': 'Estate Operations Admin',
                'role': 'admin',
                'phone_number': '+91 94470 11223',
                'is_staff': True,
                'is_superuser': True
            }
        )
        admin_user.set_password('rockadmin123456')
        admin_user.role = 'admin'
        admin_user.is_staff = True
        admin_user.is_superuser = True
        admin_user.save()

        customer_user, _ = User.objects.get_or_create(
            email='customer@rocklandspices.com',
            defaults={
                'username': 'customer@rocklandspices.com',
                'full_name': 'Basil Blessan',
                'role': 'user',
                'phone_number': '+91 98950 88776'
            }
        )
        customer_user.set_password('customer123')
        customer_user.save()

        # 2. Addresses
        addr1, _ = UserAddress.objects.get_or_create(
            user=customer_user,
            address='Estate Bungalow No. 4, Upper Meppadi Valley, Wayanad, Kerala',
            pincode='673577',
            defaults={'is_default': True}
        )
        addr2, _ = UserAddress.objects.get_or_create(
            user=customer_user,
            address='Dutch Square Suites, Peter Celli Street, Fort Kochi, Ernakulam, Kerala',
            pincode='682001',
            defaults={'is_default': False}
        )

        # 3. Categories (5 Regional Terroirs)
        cat_idukki, _ = SpiceCategory.objects.get_or_create(
            category_name='Idukki',
            defaults={'origin_region': 'Idukki', 'description': 'Highland plantations in Idukki, renowned for extra bold cardamom, high-range pepper, and heritage spices.'}
        )
        cat_nedumkandam, _ = SpiceCategory.objects.get_or_create(
            category_name='Nedumkandam',
            defaults={'origin_region': 'Nedumkandam', 'description': 'Peak cardamom hills and reserve plantation micro-lots in Nedumkandam.'}
        )
        cat_wayanad, _ = SpiceCategory.objects.get_or_create(
            category_name='Wayanad',
            defaults={'origin_region': 'Wayanad', 'description': 'Lush mist-covered Western Ghats valleys in Wayanad, famous for mountain clove buds and peppercorns.'}
        )
        cat_malabar, _ = SpiceCategory.objects.get_or_create(
            category_name='Malabar',
            defaults={'origin_region': 'Malabar', 'description': 'Historic Malabar coast and foothill estates, world-famous for Tellicherry TGSEB black pepper and mace.'}
        )
        cat_kottayam, _ = SpiceCategory.objects.get_or_create(
            category_name='Kottayam',
            defaults={'origin_region': 'Kottayam', 'description': 'Rich tropical foothill estates in Kottayam, prized for Ceylon quills, nutmeg, and aromatic spices.'}
        )

        # 4. Products with authentic imagery from UI design
        products_data = [
            {
                'category': cat_idukki,
                'name': 'Alleppey Extra Bold Reserve Cardamom',
                'botanical_name': 'Elettaria cardamomum',
                'package_weight': '250g',
                'price': Decimal('1820.00'),
                'stock_quantity': 42,
                'batch_lot': 'LOT #IDK-2025-WINTER',
                'harvest_grade': 'AGMARK Grade Special',
                'piperine_percent': '7.8% Volatiles',
                'altitude': '1,240m',
                'curing_time': '48 Hrs',
                'description': '8.5mm graded whole pods with volatile essential oil density of 8.4ml/100g. Hand-gathered in December 2024 mist harvest along high-ridge Nedumkandam micro-climates. Flawless emerald shells packed in nitrogen-flushed tins.',
                'image_url': 'https://lh3.googleusercontent.com/aida-public/AB6AXuDiU45IghHhGiPobu2_9f2eagc339kqGS-RivHxBYPKUjPcJpUh3aV4htAI_8I-eBfYIUcwRhoAGc1s8Hh1Yf78J9LAZsbjJwfvGL7W8XnYRMrXVfcFohy44J-1GxDHm4nySS88z63UUAtxXEx6YnlhOqtbDave1K_UFRF7QizI3kGLT4ma5IhxeC7Xm3-pURIDe59qnMA0Hi7bEfpQKI-lcuEyLn0wbrn46-8fwd0_Z_ML7Vhn3h7G1g'
            },
            {
                'category': cat_malabar,
                'name': 'Tellicherry Extra Bold Garbled Black Pepper (TGSEB)',
                'botanical_name': 'Piper nigrum',
                'package_weight': '250g',
                'price': Decimal('620.00'),
                'stock_quantity': 85,
                'batch_lot': 'LOT #MAL-2024-LOT9',
                'harvest_grade': 'AGMARK Extra Bold (TGSEB 4.75mm+)',
                'piperine_percent': '6.4% Piperine',
                'altitude': '980m',
                'curing_time': '36 Hrs',
                'description': 'Estate-picked Tellicherry berries allowed to fully vine-ripen before slow drying on bamboo mats. Exceptional pungency, complex citrus back-notes, and a robust culinary bite revered by international gourmets.',
                'image_url': 'https://lh3.googleusercontent.com/aida-public/AB6AXuCFGCJllvZHelCzBAOBmoxD7_zla0gsxoYohsl_LyP_eIP569c1Ro2nyTcPXYr8EZ1cS_5JbeCyud6hmSONJnd7xyzdnRZwll8tBGEGaasRXKtFl2Pw5E8egFxEEDDasY1spFzDNB0kfOQlIm43iYi73WbCzAhQc_PttHZcN2QoueAMtZ0g2FSPeWjiLa_K2-GKmCXLyddPttzyLBl-5CI6IBokUS2p1BHhLNZv9pweoI6tOxL5OKMllw'
            },
            {
                'category': cat_wayanad,
                'name': 'Wayanad Mountain Clove Buds',
                'botanical_name': 'Syzygium aromaticum',
                'package_weight': '100g',
                'price': Decimal('380.00'),
                'stock_quantity': 24,
                'batch_lot': 'LOT #WYD-2024-C9',
                'harvest_grade': 'AGMARK Grade 1 Hand-Picked',
                'piperine_percent': '19.4% Eugenol Density',
                'altitude': '1,100m',
                'curing_time': '24 Hrs',
                'description': 'Plump, intact crown cloves harvested by estate climbers from old-growth trees in the Wayanad mist forest. Intense sweet-woody fragrance packed with crystalline eugenol oils.',
                'image_url': 'https://lh3.googleusercontent.com/aida-public/AB6AXuA6QWwtHRDkZJdjPpBevTkE5__--2pKIwiJdIHcWmLAP00EYhq4Z3c9CLrOlXMDgnzAfHN6VY5Y3vxiLmSJtmsDmpahvfv93xr8BzqEl5DWdUo9Y8PAKYsXKDyn3yVjVJNAXz0cskfZzDf8KPdJhISOo7SUaxhKZ-9Hc3y2qPs-dD4xe3msJZvhdYduBoNQF-At67wC5UKpxMzZg8nsVNTo8mJN1CnB_Ed9kIVJHRDKL8t1vXJS_UaNjw'
            },
            {
                'category': cat_idukki,
                'name': 'Lakadong & Idukki Gold High-Curcumin Turmeric',
                'botanical_name': 'Curcuma longa',
                'package_weight': '250g',
                'price': Decimal('340.00'),
                'stock_quantity': 65,
                'batch_lot': 'LOT #IDK-2025-T1',
                'harvest_grade': 'AGMARK Grade Special (8%+ Curcumin)',
                'piperine_percent': '8.2% Curcumin',
                'altitude': '1,050m',
                'curing_time': '72 Hrs',
                'description': 'Pure heirloom rhizomes ground at cryogenic temperatures to lock in deep ochre curcumin pigments and earth-sweet aromatics without heat degradation.',
                'image_url': 'https://lh3.googleusercontent.com/aida-public/AB6AXuCseSpJSbVAn1tIwV4F2RuLHQkaxLBbObo0xer_PhdMlWDkI-2YXrMZLN70nbYTRgLmKkTIMtrGE6AeOHEe2KdOD5LdaxTewZd3WSY_k4ThUTaqHcmiBZS-Mp1Dl1MMlyhimyTw_uPIMNwZFJ4qkmv99WnHNusg0zTo8av2qFyoQp9I5G857nEtZKcEpxcHHOO3hB85Ir9TbDvUadwhTZf3hXYLPNUyQM2ZUUaS2t1wPQGWVHGC4R97kA'
            },
            {
                'category': cat_kottayam,
                'name': 'Ceylon True Cinnamon Quills (C5 Special)',
                'botanical_name': 'Cinnamomum verum',
                'package_weight': '200g',
                'price': Decimal('490.00'),
                'stock_quantity': 30,
                'batch_lot': 'LOT #WAY-2024-CN2',
                'harvest_grade': 'AGMARK Grade Special',
                'piperine_percent': '2.1% Cinnamaldehyde',
                'altitude': '850m',
                'curing_time': '40 Hrs',
                'description': 'Delicate multi-layered quills peeled from the inner bark of genuine Ceylon cinnamon bushes. Naturally low in coumarin with a sweet, refined woody fragrance.',
                'image_url': 'https://lh3.googleusercontent.com/aida-public/AB6AXuCFGCJllvZHelCzBAOBmoxD7_zla0gsxoYohsl_LyP_eIP569c1Ro2nyTcPXYr8EZ1cS_5JbeCyud6hmSONJnd7xyzdnRZwll8tBGEGaasRXKtFl2Pw5E8egFxEEDDasY1spFzDNB0kfOQlIm43iYi73WbCzAhQc_PttHZcN2QoueAMtZ0g2FSPeWjiLa_K2-GKmCXLyddPttzyLBl-5CI6IBokUS2p1BHhLNZv9pweoI6tOxL5OKMllw'
            },
            {
                'category': cat_malabar,
                'name': 'Malabar Sun-Cured Mace Blades',
                'botanical_name': 'Myristica fragrans',
                'package_weight': '100g',
                'price': Decimal('720.00'),
                'stock_quantity': 18,
                'batch_lot': 'LOT #MAL-2024-M4',
                'harvest_grade': 'AGMARK Grade 1 Selected',
                'piperine_percent': '4.5% Myristicin',
                'altitude': '920m',
                'curing_time': '30 Hrs',
                'description': 'Vibrant scarlet arils carefully stripped from nutmeg kernels and sun-cured until amber-translucent. Delicate savory warmth perfect for biryanis and pastry broths.',
                'image_url': 'https://lh3.googleusercontent.com/aida-public/AB6AXuDiU45IghHhGiPobu2_9f2eagc339kqGS-RivHxBYPKUjPcJpUh3aV4htAI_8I-eBfYIUcwRhoAGc1s8Hh1Yf78J9LAZsbjJwfvGL7W8XnYRMrXVfcFohy44J-1GxDHm4nySS88z63UUAtxXEx6YnlhOqtbDave1K_UFRF7QizI3kGLT4ma5IhxeC7Xm3-pURIDe59qnMA0Hi7bEfpQKI-lcuEyLn0wbrn46-8fwd0_Z_ML7Vhn3h7G1g'
            },
            {
                'category': cat_wayanad,
                'name': 'Coorg Green Peppercorn Brine Reserve',
                'botanical_name': 'Piper nigrum (Tender)',
                'package_weight': '250g',
                'price': Decimal('440.00'),
                'stock_quantity': 8,  # Critical low stock
                'batch_lot': 'LOT #CRG-2025-P2',
                'harvest_grade': 'Estate Cellar Reserve',
                'piperine_percent': '5.1% Volatiles',
                'altitude': '1,180m',
                'curing_time': 'Brine Ferment',
                'description': 'Plump unripened berries preserved immediately upon hand-picking in natural sea salt brine to retain herbaceous vegetal heat and snap.',
                'image_url': 'https://lh3.googleusercontent.com/aida-public/AB6AXuCseSpJSbVAn1tIwV4F2RuLHQkaxLBbObo0xer_PhdMlWDkI-2YXrMZLN70nbYTRgLmKkTIMtrGE6AeOHEe2KdOD5LdaxTewZd3WSY_k4ThUTaqHcmiBZS-Mp1Dl1MMlyhimyTw_uPIMNwZFJ4qkmv99WnHNusg0zTo8av2qFyoQp9I5G857nEtZKcEpxcHHOO3hB85Ir9TbDvUadwhTZf3hXYLPNUyQM2ZUUaS2t1wPQGWVHGC4R97kA'
            },
            {
                'category': cat_kottayam,
                'name': 'High-Range Roasted Garam Masala Blend',
                'botanical_name': 'Estate Heritage Formulation',
                'package_weight': '250g',
                'price': Decimal('390.00'),
                'stock_quantity': 45,
                'batch_lot': 'LOT #IDK-2025-GM1',
                'harvest_grade': 'Artisanal Batch Roast',
                'piperine_percent': '14 Essential Spices',
                'altitude': 'Western Ghats',
                'curing_time': 'Wood Roaster',
                'description': '14 whole highland spices gently wood-roasted and stone-ground. Delivers sweet cardamom top notes, earthy coriander body, and Tellicherry pepper finish.',
                'image_url': 'https://lh3.googleusercontent.com/aida-public/AB6AXuCFGCJllvZHelCzBAOBmoxD7_zla0gsxoYohsl_LyP_eIP569c1Ro2nyTcPXYr8EZ1cS_5JbeCyud6hmSONJnd7xyzdnRZwll8tBGEGaasRXKtFl2Pw5E8egFxEEDDasY1spFzDNB0kfOQlIm43iYi73WbCzAhQc_PttHZcN2QoueAMtZ0g2FSPeWjiLa_K2-GKmCXLyddPttzyLBl-5CI6IBokUS2p1BHhLNZv9pweoI6tOxL5OKMllw'
            }
        ]

        created_products = []
        for p_data in products_data:
            p, _ = SpiceProduct.objects.get_or_create(name=p_data['name'], defaults=p_data)
            created_products.append(p)

        # 5. Customer Cart Items
        cart, _ = Cart.objects.get_or_create(user=customer_user)
        CartItem.objects.get_or_create(cart=cart, product=created_products[0], defaults={'quantity': 1, 'selected_weight': '250g'})
        CartItem.objects.get_or_create(cart=cart, product=created_products[1], defaults={'quantity': 2, 'selected_weight': '250g'})
        CartItem.objects.get_or_create(cart=cart, product=created_products[2], defaults={'quantity': 1, 'selected_weight': '100g'})

        # 6. Customer Wishlist
        wishlist, _ = Wishlist.objects.get_or_create(user=customer_user)
        WishlistItem.objects.get_or_create(wishlist=wishlist, product=created_products[3])
        WishlistItem.objects.get_or_create(wishlist=wishlist, product=created_products[4])

        # 7. Orders across multiple fulfillment states
        # Order 1: Delivered
        o1, _ = SpiceOrder.objects.get_or_create(
            user=customer_user,
            delivery_address=f"{addr1.address} - PIN: {addr1.pincode}",
            total_amount=Decimal('2820.00'),
            payment_method='UPI',
            payment_status='completed',
            order_status='delivered'
        )
        OrderItem.objects.get_or_create(order=o1, product=created_products[0], defaults={'product_name': created_products[0].name, 'quantity': 1, 'unit_price': Decimal('1820.00'), 'package_weight': '250g'})
        OrderItem.objects.get_or_create(order=o1, product=created_products[1], defaults={'product_name': created_products[1].name, 'quantity': 1, 'unit_price': Decimal('620.00'), 'package_weight': '250g'})
        OrderItem.objects.get_or_create(order=o1, product=created_products[2], defaults={'product_name': created_products[2].name, 'quantity': 1, 'unit_price': Decimal('380.00'), 'package_weight': '100g'})

        # Order 2: Shipped
        o2, _ = SpiceOrder.objects.get_or_create(
            user=customer_user,
            delivery_address=f"{addr2.address} - PIN: {addr2.pincode}",
            total_amount=Decimal('1240.00'),
            payment_method='Card',
            payment_status='completed',
            order_status='shipped'
        )
        OrderItem.objects.get_or_create(order=o2, product=created_products[1], defaults={'product_name': created_products[1].name, 'quantity': 2, 'unit_price': Decimal('620.00'), 'package_weight': '250g'})

        # Order 3: Packed
        o3, _ = SpiceOrder.objects.get_or_create(
            user=customer_user,
            delivery_address=f"{addr1.address} - PIN: {addr1.pincode}",
            total_amount=Decimal('830.00'),
            payment_method='COD',
            payment_status='pending',
            order_status='packed'
        )
        OrderItem.objects.get_or_create(order=o3, product=created_products[3], defaults={'product_name': created_products[3].name, 'quantity': 1, 'unit_price': Decimal('340.00'), 'package_weight': '250g'})
        OrderItem.objects.get_or_create(order=o3, product=created_products[4], defaults={'product_name': created_products[4].name, 'quantity': 1, 'unit_price': Decimal('490.00'), 'package_weight': '200g'})

        # Order 4: Pending Packaging
        o4, _ = SpiceOrder.objects.get_or_create(
            user=customer_user,
            delivery_address=f"{addr1.address} - PIN: {addr1.pincode}",
            total_amount=Decimal('1820.00'),
            payment_method='UPI',
            payment_status='completed',
            order_status='pending'
        )
        OrderItem.objects.get_or_create(order=o4, product=created_products[0], defaults={'product_name': created_products[0].name, 'quantity': 1, 'unit_price': Decimal('1820.00'), 'package_weight': '250g'})

        # 8. Product Reviews
        ProductReview.objects.get_or_create(
            user=customer_user,
            product=created_products[0],
            defaults={
                'rating': 5,
                'review_text': 'Exceptional volatile aroma! When crushed in a brass mortar, the floral camphor notes filled our entire kitchen. True high-altitude Nedumkandam harvest.'
            }
        )
        ProductReview.objects.get_or_create(
            user=customer_user,
            product=created_products[1],
            defaults={
                'rating': 5,
                'review_text': 'Hands down the most fragrant black pepper we have sourced. Massive berry size with vibrant citrus piperine snap that elevates roasted meats.'
            }
        )
        ProductReview.objects.get_or_create(
            user=customer_user,
            product=created_products[3],
            defaults={
                'rating': 5,
                'review_text': 'Deep golden color that leaves standard store powders behind. The 8%+ curcumin richness is unmistakable in morning golden milk.'
            }
        )

        # 9. Customer Inquiry
        CustomerInquiry.objects.get_or_create(
            email='chef.mathew@malabarcuisine.in',
            defaults={
                'name': 'Chef Mathew Varghese',
                'phone': '+91 98470 54321',
                'subject': 'Bulk Tellicherry Pepper & Mace for Kochi Fine Dining',
                'message': 'We require 15kg monthly of TGSEB 4.75mm garbled black pepper and 3kg sun-cured mace blades for our Dutch heritage restaurant menu.',
                'is_addressed': False
            }
        )

        self.stdout.write(self.style.SUCCESS("Successfully seeded Rockland Spices database with complete 3NF entity dataset!"))
        self.stdout.write(self.style.SUCCESS("Admin Login: admin@rocklandspices.com / admin123"))
        self.stdout.write(self.style.SUCCESS("Customer Login: customer@rocklandspices.com / customer123"))
