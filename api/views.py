"""
ShareBite REST API Views
"""
import math
from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework import generics, status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate

from donations.models import Donation
from ngo.models import DonationRequest
from .serializers import (
    UserSerializer, RegisterSerializer,
    DonationSerializer, DonationRequestSerializer
)
from .gemini_service import ask_gemini

User = get_user_model()


# ─── AUTH ENDPOINTS ────────────────────────────────────────────────────────────

class RegisterAPIView(generics.CreateAPIView):
    """POST /api/register/ — Create a new user account."""
    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        refresh = RefreshToken.for_user(user)
        return Response({
            'message': 'Account created successfully!',
            'user': UserSerializer(user).data,
            'tokens': {
                'refresh': str(refresh),
                'access': str(refresh.access_token),
            }
        }, status=status.HTTP_201_CREATED)


class LoginAPIView(APIView):
    """POST /api/login/ — Login and get JWT tokens."""
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        username = request.data.get('username')
        password = request.data.get('password')

        if not username or not password:
            return Response(
                {'error': 'Username and password are required.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        user = authenticate(username=username, password=password)
        if user is None:
            return Response(
                {'error': 'Invalid credentials. Please try again.'},
                status=status.HTTP_401_UNAUTHORIZED
            )

        if not user.is_active:
            return Response(
                {'error': 'Account is disabled.'},
                status=status.HTTP_403_FORBIDDEN
            )

        refresh = RefreshToken.for_user(user)
        return Response({
            'message': f'Welcome back, {user.first_name or user.username}!',
            'user': UserSerializer(user).data,
            'tokens': {
                'refresh': str(refresh),
                'access': str(refresh.access_token),
            }
        })


class ProfileAPIView(generics.RetrieveUpdateAPIView):
    """GET/PUT /api/profile/ — Get or update user profile."""
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user


# ─── DONATION ENDPOINTS ────────────────────────────────────────────────────────

class DonationListCreateAPIView(generics.ListCreateAPIView):
    """GET /api/donations/ — List donations | POST — Add new donation."""
    serializer_class = DonationSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def get_queryset(self):
        qs = Donation.objects.select_related('donor').filter(
            expiry_time__gt=timezone.now()
        )
        # Filters
        status_param = self.request.query_params.get('status')
        food_type = self.request.query_params.get('food_type')
        city = self.request.query_params.get('city')

        if status_param:
            qs = qs.filter(status=status_param)
        else:
            qs = qs.filter(status='pending')
        if food_type:
            qs = qs.filter(food_type=food_type)
        if city:
            qs = qs.filter(city__icontains=city)
        return qs

    def perform_create(self, serializer):
        serializer.save(donor=self.request.user)


class DonationDetailAPIView(generics.RetrieveUpdateDestroyAPIView):
    """GET/PUT/DELETE /api/donations/<id>/"""
    serializer_class = DonationSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def get_queryset(self):
        return Donation.objects.select_related('donor')

    def perform_update(self, serializer):
        # Only donor or admin can update
        donation = self.get_object()
        if donation.donor != self.request.user and not self.request.user.is_admin_user:
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied("You do not have permission to edit this donation.")
        serializer.save()


class NearbyDonationsAPIView(APIView):
    """GET /api/donations/nearby/?lat=&lng=&radius=20"""
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def get(self, request):
        try:
            lat = float(request.query_params.get('lat', 0))
            lng = float(request.query_params.get('lng', 0))
            radius_km = float(request.query_params.get('radius', 20))
        except (TypeError, ValueError):
            return Response({'error': 'Invalid coordinates.'}, status=400)

        donations = Donation.objects.filter(
            status='pending',
            expiry_time__gt=timezone.now(),
            latitude__isnull=False,
            longitude__isnull=False
        ).select_related('donor')

        nearby = []
        for donation in donations:
            distance = _haversine(lat, lng, donation.latitude, donation.longitude)
            if distance <= radius_km:
                data = DonationSerializer(donation, context={'request': request}).data
                data['distance_km'] = round(distance, 2)
                nearby.append(data)

        nearby.sort(key=lambda x: x['distance_km'])
        return Response({
            'count': len(nearby),
            'radius_km': radius_km,
            'results': nearby
        })


class AcceptDonationAPIView(APIView):
    """POST /api/donations/<id>/accept/"""
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, pk):
        if not request.user.is_ngo:
            return Response({'error': 'Only NGOs can accept donations.'}, status=403)

        try:
            donation = Donation.objects.get(pk=pk, status='pending')
        except Donation.DoesNotExist:
            return Response({'error': 'Donation not found or already taken.'}, status=404)

        if DonationRequest.objects.filter(donation=donation, ngo=request.user).exists():
            return Response({'error': 'You already requested this donation.'}, status=400)

        req = DonationRequest.objects.create(
            donation=donation,
            ngo=request.user,
            status='accepted',
            message=request.data.get('message', '')
        )
        donation.status = 'accepted'
        donation.save()

        return Response({
            'message': 'Donation accepted successfully!',
            'request': DonationRequestSerializer(req).data
        }, status=201)


class MyDonationRequestsAPIView(generics.ListAPIView):
    """GET /api/requests/my/ — NGO's requests."""
    serializer_class = DonationRequestSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return DonationRequest.objects.filter(
            ngo=self.request.user
        ).select_related('donation', 'donation__donor')


class UpdateRequestStatusAPIView(APIView):
    """PATCH /api/requests/<id>/status/"""
    permission_classes = [permissions.IsAuthenticated]

    def patch(self, request, pk):
        try:
            req = DonationRequest.objects.get(pk=pk, ngo=request.user)
        except DonationRequest.DoesNotExist:
            return Response({'error': 'Request not found.'}, status=404)

        new_status = request.data.get('status')
        allowed = ['picked', 'completed', 'rejected']
        if new_status not in allowed:
            return Response({'error': f'Status must be one of: {allowed}'}, status=400)

        req.status = new_status
        if new_status == 'picked':
            req.actual_pickup_time = timezone.now()
        if new_status == 'completed':
            req.people_served = request.data.get('people_served')
            req.feedback = request.data.get('feedback', '')
        req.save()

        # Sync donation status
        status_map = {'picked': 'picked', 'completed': 'completed', 'rejected': 'pending'}
        req.donation.status = status_map.get(new_status, req.donation.status)
        req.donation.save()

        return Response({'message': f'Status updated to {new_status}.', 'request': DonationRequestSerializer(req).data})


# ─── AI ASSISTANT ──────────────────────────────────────────────────────────────

class AssistantAPIView(APIView):
    """POST /api/assistant/ — Chat with Gemini AI assistant."""
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        user_message = request.data.get('message', '').strip()
        conversation_history = request.data.get('history', [])

        if not user_message:
            return Response({'error': 'Message cannot be empty.'}, status=400)

        if len(user_message) > 1000:
            return Response({'error': 'Message too long (max 1000 characters).'}, status=400)

        response_text = ask_gemini(user_message, conversation_history)

        return Response({
            'message': user_message,
            'response': response_text,
            'timestamp': timezone.now().isoformat(),
        })


# ─── ANALYTICS ─────────────────────────────────────────────────────────────────

@api_view(['GET'])
@permission_classes([permissions.IsAdminUser])
def analytics_api_view(request):
    """GET /api/analytics/ — Platform analytics (admin only)."""
    total_users = User.objects.count()
    total_donations = Donation.objects.count()

    return Response({
        'users': {
            'total': total_users,
            'donors': User.objects.filter(role='donor').count(),
            'ngos': User.objects.filter(role='ngo').count(),
        },
        'donations': {
            'total': total_donations,
            'pending': Donation.objects.filter(status='pending').count(),
            'accepted': Donation.objects.filter(status='accepted').count(),
            'completed': Donation.objects.filter(status='completed').count(),
            'expired': Donation.objects.filter(status='expired').count(),
        },
        'requests': {
            'total': DonationRequest.objects.count(),
            'completed': DonationRequest.objects.filter(status='completed').count(),
        }
    })


# ─── HELPERS ───────────────────────────────────────────────────────────────────

def _haversine(lat1, lon1, lat2, lon2):
    """Calculate distance between two GPS coordinates in km."""
    R = 6371
    lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    return R * 2 * math.asin(math.sqrt(a))
