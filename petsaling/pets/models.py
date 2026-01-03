
from django.db import models
from django.contrib.auth.models import User

from django.utils import timezone


class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    phone_number = models.CharField(max_length=15, blank=True, null=True)
    address = models.TextField(blank=True, null=True, verbose_name="Full Address")
    location_text = models.CharField(max_length=255, blank=True, null=True, verbose_name="City or Area")

    def __str__(self):
        return f"Profile for {self.user.username}"

class Pet(models.Model):
    SALE = 'SALE'
    ADOPTION = 'ADOPTION'
    STATUS_CHOICES = [
        (SALE, 'For Sale'),
        (ADOPTION, 'For Adoption'),
    ]

    name = models.CharField(max_length=100)
    species = models.CharField(max_length=50) 
    breed = models.CharField(max_length=100, blank=True, null=True)
    description = models.TextField()
    
    image = models.ImageField(
        upload_to='pets/', 
        default='pets/placeholder.png' 
    )

    price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default=SALE)
    
    is_sold_or_adopted = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} ({self.species})"
    
    @property
    def display_price_paise(self):
        """Converts price from rupees to paise for Razorpay integration."""
        if self.price:
            return int(self.price * 100)
        return 0


class Order(models.Model):

    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('shipped', 'Shipped'),
        ('delivered', 'Delivered'),
    )

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    pet = models.ForeignKey('Pet', on_delete=models.CASCADE)

    amount = models.DecimalField(max_digits=10, decimal_places=2)
    is_paid = models.BooleanField(default=False)

    razorpay_order_id = models.CharField(max_length=200, blank=True, null=True)
    razorpay_payment_id = models.CharField(max_length=200, blank=True, null=True)

    delivery_status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.pet.name} - {self.delivery_status}"


class AdoptionApplication(models.Model):
    pet = models.ForeignKey(Pet, on_delete=models.CASCADE, limit_choices_to={'status': Pet.ADOPTION})
    applicant = models.ForeignKey(User, on_delete=models.CASCADE)
    reason = models.TextField(verbose_name="Why do you want to adopt this pet?")
    is_approved = models.BooleanField(default=None, null=True) 
    applied_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Application for {self.pet.name} by {self.applicant.username}"