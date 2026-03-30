from django.db import models
from django.conf import settings
from donations.models import Donation


class DonationRequest(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('accepted', 'Accepted'),
        ('rejected', 'Rejected'),
        ('picked', 'Picked Up'),
        ('completed', 'Completed'),
    ]

    donation = models.ForeignKey(Donation, on_delete=models.CASCADE, related_name='requests')
    ngo = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='ngo_requests'
    )
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    message = models.TextField(blank=True, help_text='Message from NGO to donor')
    pickup_notes = models.TextField(blank=True)
    estimated_pickup_time = models.DateTimeField(null=True, blank=True)
    actual_pickup_time = models.DateTimeField(null=True, blank=True)
    people_served = models.IntegerField(null=True, blank=True)
    feedback = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.ngo.username} → {self.donation.title} [{self.status}]"

    class Meta:
        ordering = ['-created_at']
        unique_together = ('donation', 'ngo')
        verbose_name = 'Donation Request'
        verbose_name_plural = 'Donation Requests'
