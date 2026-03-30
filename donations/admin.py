from django.contrib import admin
from .models import Donation, DonationImage


class DonationImageInline(admin.TabularInline):
    model = DonationImage
    extra = 1


@admin.register(Donation)
class DonationAdmin(admin.ModelAdmin):
    list_display = ('title', 'donor', 'food_type', 'quantity', 'status', 'city', 'expiry_time', 'created_at')
    list_filter = ('status', 'food_type', 'city', 'is_refrigerated')
    search_fields = ('title', 'donor__username', 'city', 'description')
    readonly_fields = ('created_at', 'updated_at')
    ordering = ('-created_at',)
    inlines = [DonationImageInline]

    actions = ['mark_completed', 'mark_expired']

    def mark_completed(self, request, queryset):
        queryset.update(status='completed')
        self.message_user(request, f'{queryset.count()} donations marked as completed.')
    mark_completed.short_description = 'Mark selected as completed'

    def mark_expired(self, request, queryset):
        queryset.update(status='expired')
        self.message_user(request, f'{queryset.count()} donations marked as expired.')
    mark_expired.short_description = 'Mark selected as expired'
