"""plantdisease_prediction URL Configuration

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/3.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from django.views.generic import RedirectView
from . import views

# Import our custom admin site
from .admin import plantdisease_admin_site

# Add this for media files
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    # Use our custom admin site
    path('admin/', plantdisease_admin_site.urls),
    
    # Main pages
    path('', views.HomeView.as_view(), name='home'),
    path('about/', views.about, name='about'),
    path('service/', views.service, name='service'),
    path('project/', views.project, name='project'),
    path('contact/', views.contact, name='contact'),
    path('register/', views.register, name='register'),
    path('login/', views.login_view, name='login'),
    
    # Added missing registration URLs
    path('shop/register/', views.shop_register, name='shop_register'),
    path('user/register/', views.user_register, name='user_register'),
    
    # Authentication
    path('password_reset/', views.password_reset, name='password_reset'),
    path('logout/', views.logout_view, name='logout'),
    
    # Login URLs for different user types
    path('shop/login/', views.shop_login, name='shop_login'),
    path('user/login/', views.user_login, name='user_login'),
    path('admin/login/', views.admin_login, name='admin_login'),
    
    # Required URL for Django's default authentication redirect
    path('accounts/profile/', views.profile_redirect, name='profile_redirect'),
    
    # Shop URLs
    path('shop/home/', views.shop_home, name='shop_home'),
    path('shop/profile/', views.shop_profile, name='shop_profile'),
    path('shop/categories/', views.categories, name='categories'),
    path('shop/add-category/', views.add_category, name='add_category'),
    path('shop/view-plants/<int:category_id>/', views.view_plants, name='view_plants'),
    path('shop/add-plant/<int:category_id>/', views.add_plant, name='add_plant'),
    path('shop/edit-plant/<int:plant_id>/', views.edit_plant, name='edit_plant'),
    path('shop/delete-plant/<int:plant_id>/', views.delete_plant, name='delete_plant'),
    path('shop/plant-detail/<int:plant_id>/', views.plant_detail, name='plant_detail'),
    path('shop/bookings/', views.shop_bookings, name='shop_bookings'),
    path('shop/reviews/', views.shop_reviews, name='shop_reviews'),
    path('shop/view-all-plants/', views.shop_view_all_plants, name='shop_view_all_plants'),
    
    # User URLs
    path('user/home/', views.user_home, name='user_home'),
    path('user/view-shops/', views.view_shops, name='view_shops'),
    path('user/view-categories/', views.view_categories, name='view_categories'),
    path('user/view-all-plants/', views.view_all_plants, name='view_all_plants'),
    path('user/cart/', views.user_cart, name='user_cart'),
    path('user/add-to-cart/', views.add_to_cart, name='add_to_cart'),
    path('user/remove-from-cart/', views.remove_from_cart, name='remove_from_cart'),
    path('user/payment/', views.payment_page, name='payment'),
    path('user/previous-orders/', views.view_previous_orders, name='view_previous_orders'),
    path('user/complaint/', views.complaint_form, name='complaint_form'),
    path('user/review/', views.review_form, name='review_form'),
    path('user/review/<int:order_id>/', views.review_form, name='review_order'),
    path('user/view-reviews/', views.user_view_reviews, name='user_view_reviews'),
    path('user/profile/', views.user_profile, name='user_profile'),
    path('user/plant-disease-prediction/', views.plant_disease_prediction, name='plant_disease_prediction'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)