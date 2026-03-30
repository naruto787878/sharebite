from django.db import models
from django.conf import settings
from django.utils import timezone


class Donation(models.Model):
    FOOD_TYPE_CHOICES = [
        ('cooked', 'Cooked Food'),
        ('raw', 'Raw Ingredients'),
        ('packaged', 'Packaged Food'),
        ('fruits', 'Fruits & Vegetables'),
        ('dairy', 'Dairy Products'),
        ('bakery', 'Bakery Items'),
        ('other', 'Other'),
    ]

    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('accepted', 'Accepted'),
        ('picked', 'Picked Up'),
        ('completed', 'Completed'),
        ('expired', 'Expired'),
        ('cancelled', 'Cancelled'),
    ]

    QUANTITY_UNIT_CHOICES = [
        ('kg', 'Kilograms'),
        ('servings', 'Servings'),
        ('liters', 'Liters'),
        ('packs', 'Packs'),
        ('boxes', 'Boxes'),
        ('pieces', 'Pieces'),
    ]

    donor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='donations'
    )
    title = models.CharField(max_length=200)
    food_type = models.CharField(max_length=20, choices=FOOD_TYPE_CHOICES, default='cooked')
    description = models.TextField(blank=True)
    quantity = models.DecimalField(max_digits=10, decimal_places=2)
    quantity_unit = models.CharField(max_length=20, choices=QUANTITY_UNIT_CHOICES, default='kg')
    expiry_time = models.DateTimeField()
    pickup_deadline = models.DateTimeField(null=True, blank=True)

    # Location
    address = models.TextField()
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    pincode = models.CharField(max_length=10)
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)

    # Image
    image = models.ImageField(upload_to='donations/', blank=True, null=True)

    # Status
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    is_refrigerated = models.BooleanField(default=False)
    allergen_info = models.TextField(blank=True)
    serving_size_notes = models.TextField(blank=True)

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.title} by {self.donor.username} [{self.status}]"

    @property
    def is_expired(self):
        return timezone.now() > self.expiry_time

    @property
    def is_available(self):
        return self.status == 'pending' and not self.is_expired

    @property
    def display_quantity(self):
        return f"{self.quantity} {self.get_quantity_unit_display()}"

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Donation'
        verbose_name_plural = 'Donations'


class DonationImage(models.Model):
    """Extra images for a donation."""
    donation = models.ForeignKey(Donation, on_delete=models.CASCADE, related_name='extra_images')
    image = models.ImageField(upload_to='donations/extras/')
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Image for {self.donation.title}"
