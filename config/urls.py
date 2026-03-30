"""
ShareBite URL Configuration
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),

    # Web views
    path('', include('users.urls')),
    path('donations/', include('donations.urls')),
    path('ngo/', include('ngo.urls')),

    # REST API
    path('api/', include('api.urls')),
]

# Serve media in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)

# Custom admin site header
admin.site.site_header = "ShareBite Admin"
admin.site.site_title = "ShareBite"
admin.site.index_title = "Food Donation Management"
