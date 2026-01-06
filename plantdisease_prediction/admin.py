from django.contrib import admin
from django.contrib.auth.models import User
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.safestring import mark_safe
from .models import Shop, PendingShop, ApprovedShop, RejectedShop, UserProfile, Category, Plant, Order, OrderItem, Complaint, Review
from django.db.models import Count
from django.utils import timezone
from datetime import timedelta

# Extend the default AdminSite to customize the index view
class PlantDiseaseAdminSite(admin.AdminSite):
    site_header = "PlantGuard Administration"
    site_title = "PlantGuard Admin Portal"
    index_title = "Welcome to PlantGuard Administration"
    
    def index(self, request, extra_context=None):
        # Get statistics for the dashboard
        extra_context = extra_context or {}
        
        # Total Users (excluding staff/superusers)
        total_users = User.objects.filter(is_staff=False, is_superuser=False).count()
        
        # Active Shops (Approved)
        active_shops = Shop.objects.filter(approval_status='approved').count()
        
        # Total Plant Varieties
        total_plants = Plant.objects.count()
        
        # Orders Today
        today = timezone.now().date()
        orders_today = Order.objects.filter(order_date__date=today).count()
        
        # Pass statistics to the template
        extra_context.update({
            'total_users': total_users,
            'active_shops': active_shops,
            'total_plants': total_plants,
            'orders_today': orders_today,
        })
        
        return super().index(request, extra_context)

# Create an instance of our custom admin site
plantdisease_admin_site = PlantDiseaseAdminSite(name='plantdisease_admin')

# Register the models with our custom admin site
# Extend the User admin to include Shop and UserProfile inline
class ShopInline(admin.StackedInline):
    model = Shop
    can_delete = False
    verbose_name_plural = 'Shop'

class UserProfileInline(admin.StackedInline):
    model = UserProfile
    can_delete = False
    verbose_name_plural = 'User Profile'

class UserAdmin(BaseUserAdmin):
    inlines = (ShopInline, UserProfileInline)
    list_display = ('username', 'email', 'first_name', 'last_name', 'is_staff', 'is_active')
    list_filter = ('is_staff', 'is_superuser', 'is_active')
    search_fields = ('username', 'email', 'first_name', 'last_name')

# Unregister the default User admin from our custom site
# plantdisease_admin_site.unregister(User)

# Register User with our custom admin
plantdisease_admin_site.register(User, UserAdmin)

# Custom admin views for Shops based on approval status
class PendingShopAdmin(admin.ModelAdmin):
    list_display = ('shop_name', 'owner_name', 'user', 'phone_number', 'created_at', 'approval_status')
    list_filter = ('created_at', 'approval_status')
    search_fields = ('shop_name', 'owner_name', 'user__username', 'user__email')
    readonly_fields = ('created_at',)
    actions = ['approve_shops', 'reject_shops']
    
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.filter(approval_status='pending')
    
    def approve_shops(self, request, queryset):
        queryset.update(approval_status='approved')
        self.message_user(request, f"{queryset.count()} shops approved successfully.")
    approve_shops.short_description = "Approve selected shops"
    
    def reject_shops(self, request, queryset):
        queryset.update(approval_status='rejected')
        self.message_user(request, f"{queryset.count()} shops rejected.")
    reject_shops.short_description = "Reject selected shops"

class ApprovedShopAdmin(admin.ModelAdmin):
    list_display = ('shop_name', 'owner_name', 'user', 'phone_number', 'created_at', 'approval_status')
    list_filter = ('created_at', 'approval_status')
    search_fields = ('shop_name', 'owner_name', 'user__username', 'user__email')
    readonly_fields = ('created_at',)
    actions = ['reject_shops']
    
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.filter(approval_status='approved')
    
    def reject_shops(self, request, queryset):
        queryset.update(approval_status='rejected')
        self.message_user(request, f"{queryset.count()} shops rejected.")
    reject_shops.short_description = "Reject selected shops"

class RejectedShopAdmin(admin.ModelAdmin):
    list_display = ('shop_name', 'owner_name', 'user', 'phone_number', 'created_at', 'approval_status')
    list_filter = ('created_at', 'approval_status')
    search_fields = ('shop_name', 'owner_name', 'user__username', 'user__email')
    readonly_fields = ('created_at',)
    actions = ['approve_shops']
    
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.filter(approval_status='rejected')
    
    def approve_shops(self, request, queryset):
        queryset.update(approval_status='approved')
        self.message_user(request, f"{queryset.count()} shops approved successfully.")
    approve_shops.short_description = "Approve selected shops"

# Register Shop with different views based on approval status
plantdisease_admin_site.register(PendingShop, PendingShopAdmin)
plantdisease_admin_site.register(ApprovedShop, ApprovedShopAdmin)
plantdisease_admin_site.register(RejectedShop, RejectedShopAdmin)

# UserProfile Admin
@admin.register(UserProfile, site=plantdisease_admin_site)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'phone_number', 'address')
    search_fields = ('user__username', 'user__email', 'phone_number')
    list_filter = ('user__date_joined',)

# Category Admin
@admin.register(Category, site=plantdisease_admin_site)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'shop', 'created_at')
    list_filter = ('created_at', 'shop')
    search_fields = ('name', 'shop__shop_name')
    readonly_fields = ('created_at',)
    prepopulated_fields = {'name': ('name',)}

# Plant Admin
@admin.register(Plant, site=plantdisease_admin_site)
class PlantAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'price', 'created_at')
    list_filter = ('created_at', 'category__shop', 'category')
    search_fields = ('name', 'category__name')
    readonly_fields = ('created_at',)
    list_per_page = 20

# Order Admin
@admin.register(Order, site=plantdisease_admin_site)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'order_date', 'total_amount', 'status')
    list_filter = ('status', 'order_date')
    search_fields = ('user__user__username', 'user__user__email')
    readonly_fields = ('order_date',)
    date_hierarchy = 'order_date'
    list_per_page = 20

# OrderItem Admin
@admin.register(OrderItem, site=plantdisease_admin_site)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ('order', 'plant', 'quantity', 'price')
    list_filter = ('plant__category__shop', 'order__order_date')
    search_fields = ('plant__name', 'order__user__user__username')

# Complaint Admin
@admin.register(Complaint, site=plantdisease_admin_site)
class ComplaintAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'subject', 'date_submitted', 'status')
    list_filter = ('status', 'date_submitted')
    search_fields = ('subject', 'message', 'user__user__username')
    readonly_fields = ('date_submitted',)
    list_editable = ('status',)  # Allow editing status directly in list view
    date_hierarchy = 'date_submitted'
    list_per_page = 20

# Review Admin
@admin.register(Review, site=plantdisease_admin_site)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'rating', 'date_submitted')
    list_filter = ('rating', 'date_submitted')
    search_fields = ('message', 'user__user__username')
    readonly_fields = ('date_submitted',)
    date_hierarchy = 'date_submitted'
    list_per_page = 20