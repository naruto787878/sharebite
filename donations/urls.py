from django.urls import path
from . import views

urlpatterns = [
    path('', views.donation_list_view, name='donation_list'),
    path('<int:pk>/', views.donation_detail_view, name='donation_detail'),
    path('add/', views.add_donation_view, name='add_donation'),
    path('<int:pk>/edit/', views.edit_donation_view, name='edit_donation'),
    path('<int:pk>/cancel/', views.cancel_donation_view, name='cancel_donation'),
]
