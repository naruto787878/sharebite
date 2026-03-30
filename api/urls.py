from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from . import views

urlpatterns = [
    # Auth
    path('register/', views.RegisterAPIView.as_view(), name='api_register'),
    path('login/', views.LoginAPIView.as_view(), name='api_login'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('profile/', views.ProfileAPIView.as_view(), name='api_profile'),

    # Donations
    path('donations/', views.DonationListCreateAPIView.as_view(), name='api_donations'),
    path('donations/<int:pk>/', views.DonationDetailAPIView.as_view(), name='api_donation_detail'),
    path('donations/nearby/', views.NearbyDonationsAPIView.as_view(), name='api_nearby'),
    path('donations/<int:pk>/accept/', views.AcceptDonationAPIView.as_view(), name='api_accept'),

    # Requests
    path('requests/my/', views.MyDonationRequestsAPIView.as_view(), name='api_my_requests'),
    path('requests/<int:pk>/status/', views.UpdateRequestStatusAPIView.as_view(), name='api_request_status'),

    # AI Assistant
    path('assistant/', views.AssistantAPIView.as_view(), name='api_assistant'),

    # Analytics
    path('analytics/', views.analytics_api_view, name='api_analytics'),
]
