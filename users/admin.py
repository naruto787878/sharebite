from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'role', 'first_name', 'last_name', 'is_verified', 'date_joined')
    list_filter = ('role', 'is_verified', 'is_active')
    search_fields = ('username', 'email', 'first_name', 'last_name', 'organization_name')
    ordering = ('-date_joined',)

    fieldsets = UserAdmin.fieldsets + (
        ('ShareBite Profile', {
            'fields': ('role', 'phone', 'address', 'city', 'state', 'pincode',
                       'profile_image', 'bio', 'is_verified',
                       'organization_name', 'registration_number')
        }),
    )

    add_fieldsets = UserAdmin.add_fieldsets + (
        ('ShareBite Profile', {
            'fields': ('role', 'email', 'first_name', 'last_name', 'phone')
        }),
    )
