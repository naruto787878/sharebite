from django.urls import path
from . import views

urlpatterns = [
    path('dashboard/', views.ngo_dashboard_view, name='ngo_dashboard'),
    path('accept/<int:pk>/', views.accept_donation_view, name='accept_donation'),
    path('request/<int:pk>/picked/', views.mark_picked_view, name='mark_picked'),
    path('request/<int:pk>/completed/', views.mark_completed_view, name='mark_completed'),
    path('request/<int:pk>/reject/', views.reject_donation_view, name='reject_donation'),
    path('nearby/', views.nearby_donations_view, name='nearby_donations'),
]
