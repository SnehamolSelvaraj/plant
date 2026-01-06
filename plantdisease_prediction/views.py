from django.shortcuts import render, redirect
from django.views import View
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.csrf import csrf_protect
from django.utils.decorators import method_decorator
from django.http import JsonResponse
from django.middleware.csrf import get_token
from .models import Shop, UserProfile, Category, Plant, Order, OrderItem, Complaint, Review

class HomeView(View):
    def get(self, request):
        return render(request, 'index.html')


def register(request):
    # Show only the registration role selection
    return render(request, 'register.html', {'show_register': True})


def login_view(request):
    # Check if we need to show a specific form
    context = {}
    
    # Check if we should show admin form
    if request.GET.get('show') == 'admin':
        context['show_admin_form'] = True
    
    # Render the new login page
    return render(request, 'login.html', context)

@csrf_protect
def password_reset(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        new_password = request.POST.get('new_password')
        confirm_password = request.POST.get('confirm_password')
        
        # Check if passwords match
        if new_password != confirm_password:
            messages.error(request, 'Passwords do not match!')
            return render(request, 'password_reset.html')
        
        # Check if password is strong enough
        if len(new_password) < 6:
            messages.error(request, 'Password must be at least 6 characters long!')
            return render(request, 'password_reset.html')
        
        # Check if user exists with this email
        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            messages.error(request, 'No user found with this email address!')
            return render(request, 'password_reset.html')
        
        # Update the user's password
        user.set_password(new_password)
        user.save()
        
        # Authenticate and login the user automatically
        authenticated_user = authenticate(username=user.username, password=new_password)
        if authenticated_user:
            login(request, authenticated_user)
            
            # Redirect to appropriate home page based on user type
            if hasattr(authenticated_user, 'shop'):
                messages.success(request, 'Password reset successfully! You have been logged in.')
                return redirect('shop_home')
            elif hasattr(authenticated_user, 'userprofile'):
                messages.success(request, 'Password reset successfully! You have been logged in.')
                return redirect('user_home')
            else:
                # For admin or other user types
                messages.success(request, 'Password reset successfully! You have been logged in.')
                return redirect('login')
        else:
            messages.success(request, 'Password reset successfully! You can now login with your new password.')
            return redirect('login')
    
    return render(request, 'password_reset.html')

@csrf_protect
def shop_register(request):
    if request.method == 'POST':
        # Get form data
        shop_name = request.POST.get('shop_name')
        owner_name = request.POST.get('owner_name')
        shop_details = request.POST.get('shop_details')
        phone_number = request.POST.get('phone_number')
        address = request.POST.get('address')
        email = request.POST.get('email')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')
        
        # Validate password confirmation
        if password != confirm_password:
            messages.error(request, 'Passwords do not match')
            return render(request, 'register.html', {'show_register': True})
        
        # Check if user already exists
        if User.objects.filter(username=email).exists():
            messages.error(request, 'Email already registered as a user')
            return render(request, 'register.html', {'show_register': True})
        
        # Create user
        user = User.objects.create_user(username=email, email=email, password=password)
        
        # Create shop profile with new fields
        Shop.objects.create(
            user=user, 
            shop_name=shop_name, 
            owner_name=owner_name, 
            shop_details=shop_details,
            phone_number=phone_number,
            address=address
        )
        
        # Store email in session for auto-fill
        request.session['prefill_email'] = email
        
        # Auto-login the user
        user = authenticate(username=email, password=password)
        if user:
            login(request, user)
            messages.success(request, 'Shop registration successful!')
            # Check if user is admin/staff
            if user.is_staff:
                return redirect('/admin/')
            else:
                return redirect('shop_home')
    
    # Pass prefill data to template
    prefill_email = request.session.get('prefill_email', '')
    
    return render(request, 'register.html', {'prefill_email': prefill_email, 'show_register': True})



def about(request):
    return render(request, 'about.html')

def service(request):
    return render(request, 'service.html')

def project(request):
    return render(request, 'project.html')

def contact(request):
    return render(request, 'contact.html')

@csrf_protect
def user_register(request):
    if request.method == 'POST':
        # Get form data
        full_name = request.POST.get('full_name')
        email = request.POST.get('email')
        phone_number = request.POST.get('phone_number')
        address = request.POST.get('address')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')
        
        # Validate password confirmation
        if password != confirm_password:
            messages.error(request, 'Passwords do not match')
            return render(request, 'register.html', {'show_register': True})
        
        # Split full name into first and last name
        name_parts = full_name.split(' ', 1)
        first_name = name_parts[0]
        last_name = name_parts[1] if len(name_parts) > 1 else ''
        
        # Check if user already exists
        if User.objects.filter(username=email).exists():
            messages.error(request, 'Email already registered')
            return render(request, 'register.html', {'show_register': True})
        
        # Create user
        user = User.objects.create_user(username=email, email=email, password=password, 
                                       first_name=first_name, last_name=last_name)
        
        # Create user profile with phone and address
        UserProfile.objects.create(user=user, phone_number=phone_number, address=address)
        
        # Store email in session for auto-fill
        request.session['prefill_email'] = email
        
        # Auto-login the user
        user = authenticate(username=email, password=password)
        if user:
            login(request, user)
            messages.success(request, 'User registration successful!')
            # Check if user is admin/staff
            if user.is_staff:
                return redirect('/admin/')
            else:
                return redirect('user_home')
    
    # Pass prefill data to template
    prefill_email = request.session.get('prefill_email', '')
    
    return render(request, 'register.html', {'prefill_email': prefill_email, 'show_register': True})

@csrf_protect
def shop_login(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        
        user = authenticate(username=email, password=password)
        if user:
            login(request, user)
            # Clear prefill session data
            if 'prefill_email' in request.session:
                del request.session['prefill_email']
                
            # Check if user is admin/staff
            if user.is_staff:
                return redirect('/admin/')
                
            # Check if user is a shop
            elif hasattr(user, 'shop'):
                return redirect('shop_home')
            else:
                messages.error(request, 'Invalid credentials for shop')
                return render(request, 'login.html')
        else:
            messages.error(request, 'Invalid credentials')
    
    return render(request, 'login.html')

@csrf_protect
def user_login(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        
        user = authenticate(username=email, password=password)
        if user:
            login(request, user)
            # Clear prefill session data
            if 'prefill_email' in request.session:
                del request.session['prefill_email']
                
            # Check if user is admin/staff
            if user.is_staff:
                return redirect('/admin/')
                
            # Check if user is a regular user
            elif hasattr(user, 'userprofile'):
                return redirect('user_home')
            else:
                messages.error(request, 'Invalid credentials for user')
                return render(request, 'login.html')
        else:
            messages.error(request, 'Invalid credentials')
    
    return render(request, 'login.html')

@csrf_protect
def admin_login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        user = authenticate(username=username, password=password)
        if user and user.is_staff:
            login(request, user)
            messages.success(request, 'Admin login successful!')
            # Redirect to admin dashboard after successful login
            next_url = request.POST.get('next')
            if next_url:
                return redirect(next_url)
            return redirect('/admin/')
        else:
            messages.error(request, 'Invalid admin credentials')
            # Show the login form with error message
            return render(request, 'login.html', {'show_admin_form': True})
    
    # For GET requests, show the login form
    return render(request, 'login.html', {'show_admin_form': True})

def logout_view(request):
    from django.contrib.auth import logout
    logout(request)
    return redirect('home')


def profile_redirect(request):
    """Redirect users based on their role after login"""
    if not request.user.is_authenticated:
        return redirect('login')
    
    # Check if user is admin/staff
    if request.user.is_staff:
        return redirect('/admin/')
    
    # Check if user is a shop
    elif hasattr(request.user, 'shop'):
        return redirect('shop_home')
    
    # Check if user is a regular user
    elif hasattr(request.user, 'userprofile'):
        return redirect('user_home')
    
    # Default redirect to login
    return redirect('login')

@login_required
def shop_profile(request):
    # Check if user is a shop
    if not hasattr(request.user, 'shop'):
        return redirect('register')
    
    shop = request.user.shop
    
    if request.method == 'POST':
        # Update shop profile
        shop.shop_name = request.POST.get('shop_name')
        shop.owner_name = request.POST.get('owner_name')
        shop.shop_details = request.POST.get('shop_details')
        shop.phone_number = request.POST.get('phone_number')
        shop.address = request.POST.get('address')
        shop.save()
        
        # Update user email
        request.user.email = request.POST.get('email')
        request.user.save()
        
        messages.success(request, 'Profile updated successfully!')
        return redirect('shop_profile')
    
    context = {
        'shop': shop,
        'user': request.user
    }
    return render(request, 'shop_profile.html', context)

@login_required
def user_profile(request):
    # Check if user is a regular user
    if not hasattr(request.user, 'userprofile'):
        return redirect('register')
    
    user_profile = request.user.userprofile
    
    if request.method == 'POST':
        # Update user profile
        request.user.first_name = request.POST.get('first_name')
        request.user.last_name = request.POST.get('last_name')
        request.user.email = request.POST.get('email')
        request.user.save()
        
        user_profile.phone_number = request.POST.get('phone_number')
        user_profile.address = request.POST.get('address')
        user_profile.save()
        
        messages.success(request, 'Profile updated successfully!')
        return redirect('user_profile')
    
    context = {
        'user_profile': user_profile,
        'user': request.user
    }
    return render(request, 'user_profile.html', context)

def shop_home(request):
    return render(request, 'shop_home.html')

def user_home(request):
    return render(request, 'user_home.html')

# Category Views
@login_required
def add_category(request):
    # Check if user is a shop
    if not hasattr(request.user, 'shop'):
        messages.error(request, 'User is not a shop.')
        return redirect('register')
    
    if request.method == 'POST':
        try:
            name = request.POST.get('name', '').strip()
            description = request.POST.get('description', '').strip()
            image = request.FILES.get('image')
            
            # Validate required fields
            if not name:
                messages.error(request, 'Category name is required.')
                return render(request, 'add_category.html')
            
            # Create category
            category = Category.objects.create(
                shop=request.user.shop,
                name=name,
                description=description,
                image=image
            )
            
            messages.success(request, 'Category added successfully!')
        except Exception as e:
            messages.error(request, f'Error adding category: {str(e)}')
        
        return redirect('categories')
    
    return render(request, 'add_category.html')

@login_required
def categories(request):
    # Check if user is a shop
    if not hasattr(request.user, 'shop'):
        messages.error(request, 'User is not a shop.')
        return redirect('register')
    
    try:
        categories = Category.objects.filter(shop=request.user.shop)
        print(f"[DEBUG] Found {categories.count()} categories for shop {request.user.shop}")
    except Exception as e:
        print(f"[ERROR] Failed to fetch categories: {str(e)}")
        messages.error(request, f'Error fetching categories: {str(e)}')
        categories = []
    
    return render(request, 'categories.html', {'categories': categories})

@login_required
def add_plant(request, category_id):
    # Check if user is a shop
    if not hasattr(request.user, 'shop'):
        return redirect('register')
    
    category = Category.objects.get(id=category_id, shop=request.user.shop)
    
    if request.method == 'POST':
        name = request.POST.get('name')
        price = request.POST.get('price')
        image = request.FILES.get('image')
        
        Plant.objects.create(
            category=category,
            name=name,
            price=price,
            image=image
        )
        
        messages.success(request, 'Plant added successfully!')
        return redirect('view_plants', category_id=category_id)
    
    return render(request, 'add_plant.html', {'category': category})

@login_required
def view_plants(request, category_id):
    # Check if user is a shop
    if not hasattr(request.user, 'shop'):
        return redirect('register')
    
    category = Category.objects.get(id=category_id, shop=request.user.shop)
    plants = Plant.objects.filter(category=category)
    
    return render(request, 'view_plants.html', {
        'category': category,
        'plants': plants
    })

@login_required
def edit_plant(request, plant_id):
    # Check if user is a shop
    if not hasattr(request.user, 'shop'):
        return redirect('register')
    
    plant = Plant.objects.get(id=plant_id, category__shop=request.user.shop)
    
    if request.method == 'POST':
        plant.name = request.POST.get('name')
        plant.price = request.POST.get('price')
        
        if request.FILES.get('image'):
            plant.image = request.FILES.get('image')
            
        plant.save()
        
        messages.success(request, 'Plant updated successfully!')
        return redirect('view_plants', category_id=plant.category.id)
    
    return render(request, 'edit_plant.html', {'plant': plant})

@login_required
def delete_plant(request, plant_id):
    # Check if user is a shop
    if not hasattr(request.user, 'shop'):
        return redirect('register')
    
    plant = Plant.objects.get(id=plant_id, category__shop=request.user.shop)
    
    if request.method == 'POST':
        plant.delete()
        messages.success(request, 'Plant deleted successfully!')
        return redirect('view_plants', category_id=plant.category.id)
    
    return render(request, 'delete_plant.html', {'plant': plant})

@login_required
def plant_detail(request, plant_id):
    # Check if user is a shop
    if not hasattr(request.user, 'shop'):
        return redirect('register')
    
    plant = Plant.objects.get(id=plant_id, category__shop=request.user.shop)
    return render(request, 'plant_detail.html', {'plant': plant})

# User Views
@login_required
def view_shops(request):
    shops = Shop.objects.all()
    return render(request, 'view_shops.html', {'shops': shops})

@login_required
def view_categories(request):
    # Check if user is a regular user
    if not hasattr(request.user, 'userprofile'):
        return redirect('register')
    
    # Get all categories from all shops, excluding test categories
    categories = Category.objects.exclude(
        name__icontains='test'
    ).select_related('shop')
    
    return render(request, 'view_categories.html', {'categories': categories})

@login_required
def view_all_plants(request):
    # Check if user is a regular user
    if not hasattr(request.user, 'userprofile'):
        return redirect('register')
    
    # Get all categories with their plants
    categories = Category.objects.prefetch_related('plants').select_related('shop')
    
    # Organize data by categories
    category_data = []
    for category in categories:
        plants = category.plants.all()
        if plants.exists():  # Only include categories that have plants
            category_data.append({
                'category': category,
                'plants': plants
            })
    
    # Get cart item count
    cart_items = request.session.get('cart_items', [])
    cart_count = len(cart_items)
    
    return render(request, 'view_all_plants.html', {
        'category_data': category_data,
        'cart_count': cart_count
    })

# Cart Views
@login_required
def user_cart(request):
    # Check if user is a regular user
    if not hasattr(request.user, 'userprofile'):
        return redirect('register')
    
    # For now, we'll simulate cart items with session storage
    # In a real application, you might want to use a database model for carts
    cart_items = request.session.get('cart_items', [])
    
    # Get plant details for cart items
    plants = []
    total_price = 0
    
    if cart_items:
        plant_ids = [item['plant_id'] for item in cart_items]
        plants_queryset = Plant.objects.filter(id__in=plant_ids).select_related('category__shop')
        
        # Create a dictionary for quick lookup
        plant_dict = {plant.id: plant for plant in plants_queryset}
        
        # Process cart items
        for item in cart_items:
            plant = plant_dict.get(item['plant_id'])
            if plant:
                quantity = item.get('quantity', 1)
                item_total = float(plant.price) * quantity
                total_price += item_total
                
                plants.append({
                    'plant': plant,
                    'quantity': quantity,
                    'item_total': item_total
                })
    
    return render(request, 'cart.html', {
        'cart_items': plants,
        'total_price': total_price
    })

@login_required
def add_to_cart(request):
    if request.method == 'POST' and hasattr(request.user, 'userprofile'):
        plant_id = request.POST.get('plant_id')
        quantity = int(request.POST.get('quantity', 1))
        
        # Get or initialize cart in session
        cart_items = request.session.get('cart_items', [])
        
        # Check if plant is already in cart
        found = False
        for item in cart_items:
            if item['plant_id'] == int(plant_id):
                item['quantity'] = quantity  # Set quantity instead of adding
                found = True
                break
        
        # If not found, add new item
        if not found:
            cart_items.append({
                'plant_id': int(plant_id),
                'quantity': quantity
            })
        
        # Save cart back to session
        request.session['cart_items'] = cart_items
        request.session.modified = True
        
        return JsonResponse({'success': True, 'message': 'Cart updated successfully!'})
    
    return JsonResponse({'success': False, 'message': 'Invalid request'})

@login_required
def remove_from_cart(request):
    if request.method == 'POST' and hasattr(request.user, 'userprofile'):
        plant_id = request.POST.get('plant_id')
        
        # Get cart from session
        cart_items = request.session.get('cart_items', [])
        
        # Remove item from cart
        cart_items = [item for item in cart_items if item['plant_id'] != int(plant_id)]
        
        # Save cart back to session
        request.session['cart_items'] = cart_items
        request.session.modified = True
        
        return JsonResponse({'success': True, 'message': 'Item removed from cart successfully!'})
    
    return JsonResponse({'success': False, 'message': 'Invalid request'})

@login_required
def payment_page(request):
    # Check if user is a regular user
    if not hasattr(request.user, 'userprofile'):
        return redirect('register')
    
    # Get items to purchase from GET parameters or session
    plant_ids = request.GET.getlist('plant_ids')
    
    # Convert to integers
    try:
        plant_ids = [int(pid) for pid in plant_ids]
    except ValueError:
        # If there's an issue with plant IDs, redirect to cart
        return redirect('user_cart')
    
    # If no plant IDs provided, check if buying all from cart
    if not plant_ids:
        cart_items = request.session.get('cart_items', [])
        plant_ids = [item['plant_id'] for item in cart_items]
    
    # Get plant details
    plants = []
    total_price = 0
    
    if plant_ids:
        plants_queryset = Plant.objects.filter(id__in=plant_ids).select_related('category__shop')
        
        # If buying specific items, get quantities from cart
        if request.GET.getlist('plant_ids'):
            # Get quantities from cart for individual purchases
            cart_items = request.session.get('cart_items', [])
            cart_dict = {item['plant_id']: item['quantity'] for item in cart_items}
            
            for plant in plants_queryset:
                quantity = cart_dict.get(plant.id, 1)
                item_total = float(plant.price) * quantity
                total_price += item_total
                
                plants.append({
                    'plant': plant,
                    'quantity': quantity,
                    'item_total': item_total
                })
        else:
            # For "Buy All", get quantities from cart
            cart_items = request.session.get('cart_items', [])
            cart_dict = {item['plant_id']: item['quantity'] for item in cart_items}
            
            for plant in plants_queryset:
                quantity = cart_dict.get(plant.id, 1)
                item_total = float(plant.price) * quantity
                total_price += item_total
                
                plants.append({
                    'plant': plant,
                    'quantity': quantity,
                    'item_total': item_total
                })
    
    # Handle payment submission
    if request.method == 'POST':
        # Get payment method
        payment_method = request.POST.get('payment_method', 'credit-card')
        
        # Create order record
        user_profile = request.user.userprofile
        order = Order.objects.create(
            user=user_profile,
            total_amount=total_price,
            status='Completed'
        )
        
        # Create order items
        for item in plants:
            OrderItem.objects.create(
                order=order,
                plant=item['plant'],
                quantity=item['quantity'],
                price=item['plant'].price
            )
        
        # Clear cart
        if 'cart_items' in request.session:
            del request.session['cart_items']
            request.session.modified = True
        
        # Redirect to order confirmation or history page
        return redirect('view_previous_orders')
    
    return render(request, 'payment.html', {
        'cart_items': plants,
        'total_price': total_price
    })

@login_required
def view_previous_orders(request):
    # Check if user is a regular user
    if not hasattr(request.user, 'userprofile'):
        return redirect('register')
    
    # Get all orders for the user
    user_profile = request.user.userprofile
    orders = Order.objects.filter(user=user_profile).prefetch_related('items__plant__category__shop').order_by('-order_date')
    
    # Calculate item totals
    for order in orders:
        for item in order.items.all():
            item.total_price = float(item.price) * item.quantity
    
    return render(request, 'previous_orders.html', {'orders': orders})

@login_required
def complaint_form(request):
    # Check if user is a regular user
    if not hasattr(request.user, 'userprofile'):
        return redirect('register')
    
    if request.method == 'POST':
        subject = request.POST.get('subject')
        message = request.POST.get('message')
        image = request.FILES.get('image') if 'image' in request.FILES else None
        
        # Create complaint
        user_profile = request.user.userprofile
        complaint = Complaint.objects.create(
            user=user_profile,
            subject=subject,
            message=message,
            image=image
        )
        
        messages.success(request, 'Your complaint has been submitted successfully!')
        return redirect('complaint_form')
    
    return render(request, 'complaint_form.html')

@login_required
def review_form(request, order_id=None):
    # Check if user is a regular user
    if not hasattr(request.user, 'userprofile'):
        return redirect('register')
    
    # Get the order if order_id is provided
    order = None
    if order_id:
        try:
            order = Order.objects.get(id=order_id, user=request.user.userprofile)
        except Order.DoesNotExist:
            messages.error(request, 'Order not found.')
            return redirect('view_previous_orders')
    
    if request.method == 'POST':
        rating = request.POST.get('rating')
        message = request.POST.get('message')
        
        # Create review
        user_profile = request.user.userprofile
        review = Review.objects.create(
            user=user_profile,
            order=order,
            rating=rating,
            message=message
        )
        
        messages.success(request, 'Your review has been submitted successfully!')
        return redirect('view_previous_orders')
    
    context = {
        'order': order
    }
    return render(request, 'review_form.html', context)


@login_required
def user_view_reviews(request):
    # Check if user is a regular user
    if not hasattr(request.user, 'userprofile'):
        return redirect('register')
    
    # Get all reviews from users, ordered by submission date
    reviews = Review.objects.select_related('user__user').prefetch_related('order__items__plant').order_by('-date_submitted')
    
    return render(request, 'user_view_reviews.html', {'reviews': reviews})

@login_required
def shop_bookings(request):
    # Check if user is a shop
    if not hasattr(request.user, 'shop'):
        return redirect('register')
    
    # Get the current shop
    shop = request.user.shop
    
    # Get all orders that contain plants from this shop
    # First get all plants from this shop
    from .models import Order
    
    # Get orders that have items from this shop's plants
    orders = Order.objects.filter(
        items__plant__category__shop=shop
    ).distinct().prefetch_related(
        'items__plant__category__shop',
        'user__user'
    ).order_by('-order_date')
    
    # Add item totals to each order
    for order in orders:
        order.total_amount = 0
        for item in order.items.all():
            item.total_price = float(item.price) * item.quantity
            order.total_amount += item.total_price
    
    return render(request, 'shop_bookings.html', {'orders': orders})

@login_required
def shop_reviews(request):
    # Check if user is a shop
    if not hasattr(request.user, 'shop'):
        return redirect('register')
    
    # Get all reviews from users
    reviews = Review.objects.select_related('user__user').prefetch_related('order__items__plant').order_by('-date_submitted')
    
    return render(request, 'shop_reviews.html', {'reviews': reviews})

@login_required
def shop_view_all_plants(request):
    # Check if user is a shop
    if not hasattr(request.user, 'shop'):
        return redirect('register')
    
    # Get the current shop
    shop = request.user.shop
    
    # Get all categories with their plants for this shop
    categories = Category.objects.filter(shop=shop).prefetch_related('plants')
    
    # Organize data by categories
    category_data = []
    for category in categories:
        plants = category.plants.all()
        if plants.exists():  # Only include categories that have plants
            category_data.append({
                'category': category,
                'plants': plants
            })
    
    return render(request, 'shop_view_all_plants.html', {
        'category_data': category_data
    })


@login_required
def plant_disease_prediction(request):
    # Check if user is a regular user
    if not hasattr(request.user, 'userprofile'):
        return redirect('register')
    
    if request.method == 'POST' and 'image' in request.FILES:
        from tensorflow.keras.preprocessing import image as keras_image
        from tensorflow.keras.models import load_model
        import numpy as np
        import os
        
        uploaded_image = request.FILES['image']
        
        # Save the uploaded image temporarily
        temp_image_path = os.path.join('media', 'temp', uploaded_image.name)
        os.makedirs(os.path.dirname(temp_image_path), exist_ok=True)
        
        with open(temp_image_path, 'wb+') as destination:
            for chunk in uploaded_image.chunks():
                destination.write(chunk)
        
        try:
            # Load the trained model
            model_path = os.path.join('ml_model', 'plant_disease_model.h5')
            model = load_model(model_path)
            
            # Define class names (these should match your training labels)
            CLASS_NAMES = [
                'Tomato Healthy',
                'Tomato Bacterial Spot',
                'Tomato Early Blight',
                'Tomato Late Blight',
                'Tomato Leaf Mold',
                'Tomato Septoria Leaf Spot',
                'Tomato Spider Mites',
                'Tomato Target Spot',
                'Tomato Yellow Leaf Curl Virus',
                'Tomato Mosaic Virus',
                'Potato Healthy',
                'Potato Early Blight',
                'Potato Late Blight',
                'Pepper Healthy',
                'Pepper Bacterial Spot'
            ]
            
            # Treatment suggestions for each disease
            TREATMENTS = {
                'Tomato Healthy': 'Plant is healthy. Maintain regular watering and care.',
                'Tomato Bacterial Spot': 'Remove affected leaves, avoid overhead watering, apply copper-based fungicide.',
                'Tomato Early Blight': 'Apply fungicides like chlorothalonil, remove affected foliage.',
                'Tomato Late Blight': 'Use copper-based fungicide, ensure proper air circulation, avoid excess moisture.',
                'Tomato Leaf Mold': 'Improve ventilation, apply fungicides, avoid overhead watering.',
                'Tomato Septoria Leaf Spot': 'Remove infected leaves, apply fungicides, improve air circulation.',
                'Tomato Spider Mites': 'Use insecticidal soap, increase humidity, apply neem oil.',
                'Tomato Target Spot': 'Apply copper-based fungicides, remove affected plant parts.',
                'Tomato Yellow Leaf Curl Virus': 'Control whiteflies, remove infected plants, use resistant varieties.',
                'Tomato Mosaic Virus': 'Remove infected plants, disinfect tools, avoid tobacco products.',
                'Potato Healthy': 'Plant is healthy. Maintain regular watering and care.',
                'Potato Early Blight': 'Apply fungicides, remove affected foliage, ensure proper spacing.',
                'Potato Late Blight': 'Use copper-based fungicide, ensure proper air circulation.',
                'Pepper Healthy': 'Plant is healthy. Maintain regular watering and care.',
                'Pepper Bacterial Spot': 'Avoid overhead watering, apply copper-based fungicide, ensure proper spacing.'
            }
            
            # Preprocess the image
            img = keras_image.load_img(temp_image_path, target_size=(224, 224))
            img_array = keras_image.img_to_array(img)
            img_array = img_array / 255.0  # Normalize
            img_array = np.expand_dims(img_array, axis=0)  # Add batch dimension
            
            # Make prediction
            predictions = model.predict(img_array)
            class_index = np.argmax(predictions)
            confidence = predictions[0][class_index] * 100
            predicted_disease = CLASS_NAMES[class_index]
            treatment = TREATMENTS.get(predicted_disease, 'No specific treatment available for this condition.')
            
            # Clean up temporary file
            os.remove(temp_image_path)
            
            return render(request, 'plant_disease_prediction.html', {
                'predicted_disease': predicted_disease,
                'confidence': round(confidence, 2),
                'treatment': treatment,
                'uploaded_image': uploaded_image
            })
        except Exception as e:
            # Clean up temporary file in case of error
            if os.path.exists(temp_image_path):
                os.remove(temp_image_path)
            
            # Return with error message
            return render(request, 'plant_disease_prediction.html', {
                'error': f'Error processing image: {str(e)}'
            })
    
    return render(request, 'plant_disease_prediction.html')