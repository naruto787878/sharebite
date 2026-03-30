from django.contrib import admin
from .models import DonationRequest


@admin.register(DonationRequest)
class DonationRequestAdmin(admin.ModelAdmin):
    list_display = ('donation', 'ngo', 'status', 'estimated_pickup_time', 'people_served', 'created_at')
    list_filter = ('status',)
    search_fields = ('donation__title', 'ngo__username')
    readonly_fields = ('created_at', 'updated_at')
    ordering = ('-created_at',)
