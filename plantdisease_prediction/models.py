from django.db import models
from django.contrib.auth.models import User

class Shop(models.Model):
    APPROVAL_STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ]
    
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    shop_name = models.CharField(max_length=100)
    owner_name = models.CharField(max_length=100, blank=True)
    shop_details = models.TextField(blank=True)
    address = models.TextField(blank=True, null=True)
    phone_number = models.CharField(max_length=15, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    approval_status = models.CharField(max_length=10, choices=APPROVAL_STATUS_CHOICES, default='pending')
    
    def __str__(self):
        return self.shop_name

class PendingShop(Shop):
    class Meta:
        proxy = True
        verbose_name = 'Pending Shop'
        verbose_name_plural = 'Pending Shops'

class ApprovedShop(Shop):
    class Meta:
        proxy = True
        verbose_name = 'Approved Shop'
        verbose_name_plural = 'Approved Shops'

class RejectedShop(Shop):
    class Meta:
        proxy = True
        verbose_name = 'Rejected Shop'
        verbose_name_plural = 'Rejected Shops'

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    phone_number = models.CharField(max_length=15, blank=True, null=True)
    address = models.TextField(blank=True, null=True)
    
    def __str__(self):
        return self.user.username

class Category(models.Model):
    shop = models.ForeignKey(Shop, on_delete=models.CASCADE, related_name='categories')
    name = models.CharField(max_length=100)
    image = models.ImageField(upload_to='categories/', blank=True, null=True)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.name

class Plant(models.Model):
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='plants')
    name = models.CharField(max_length=100)
    image = models.ImageField(upload_to='plants/', blank=True, null=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.name

class Order(models.Model):
    user = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name='orders')
    order_date = models.DateTimeField(auto_now_add=True)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=20, default='Completed')  # Completed, Cancelled, etc.
    
    def __str__(self):
        return f"Order {self.id} by {self.user.user.username}"

class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    plant = models.ForeignKey(Plant, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    price = models.DecimalField(max_digits=10, decimal_places=2)  # Price at time of purchase
    
    def __str__(self):
        return f"{self.quantity} x {self.plant.name}"

class Complaint(models.Model):
    user = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name='complaints')
    subject = models.CharField(max_length=200)
    message = models.TextField()
    image = models.ImageField(upload_to='complaints/', blank=True, null=True)
    date_submitted = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, default='Pending')  # Pending, Resolved, etc.
    
    def __str__(self):
        return f"Complaint #{self.id}: {self.subject}"

class Review(models.Model):
    user = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name='reviews')
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='reviews', null=True, blank=True)
    rating = models.IntegerField(choices=[(i, i) for i in range(1, 6)])  # 1-5 stars
    message = models.TextField()
    date_submitted = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Review #{self.id}: {self.rating} stars"
