from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Count, Q
from .forms import RegisterForm, LoginForm, ProfileUpdateForm
from donations.models import Donation
from ngo.models import DonationRequest


def home_view(request):
    """Landing page with stats and overview."""
    stats = {
        'total_donations': Donation.objects.count(),
        'completed': Donation.objects.filter(status='completed').count(),
        'active': Donation.objects.filter(status='pending').count(),
        'donors': Donation.objects.values('donor').distinct().count(),
    }
    recent_donations = Donation.objects.filter(
        status='pending'
    ).select_related('donor').order_by('-created_at')[:6]
    return render(request, 'home.html', {'stats': stats, 'donations': recent_donations})


def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Welcome to ShareBite, {user.first_name}! 🎉')
            return redirect('dashboard')
        else:
            messages.error(request, 'Please fix the errors below.')
    else:
        form = RegisterForm()
    return render(request, 'users/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'Welcome back, {user.first_name}!')
            return redirect('dashboard')
        else:
            messages.error(request, 'Invalid credentials. Please try again.')
    else:
        form = LoginForm()
    return render(request, 'users/login.html', {'form': form})


def logout_view(request):
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('home')


@login_required
def dashboard_view(request):
    """Route user to appropriate dashboard based on role."""
    user = request.user
    if user.is_admin_user:
        return redirect('admin_dashboard')
    elif user.is_ngo:
        return redirect('ngo_dashboard')
    else:
        return redirect('donor_dashboard')


@login_required
def donor_dashboard_view(request):
    user = request.user
    donations = Donation.objects.filter(donor=user).order_by('-created_at')
    stats = {
        'total': donations.count(),
        'pending': donations.filter(status='pending').count(),
        'accepted': donations.filter(status='accepted').count(),
        'completed': donations.filter(status='completed').count(),
    }
    return render(request, 'users/donor_dashboard.html', {
        'donations': donations[:10],
        'stats': stats,
    })


@login_required
def admin_dashboard_view(request):
    if not request.user.is_admin_user:
        messages.error(request, 'Access denied.')
        return redirect('dashboard')

    from users.models import User
    users = User.objects.all()
    donations = Donation.objects.select_related('donor').order_by('-created_at')

    stats = {
        'total_users': users.count(),
        'total_donors': users.filter(role='donor').count(),
        'total_ngos': users.filter(role='ngo').count(),
        'total_donations': donations.count(),
        'pending_donations': donations.filter(status='pending').count(),
        'completed_donations': donations.filter(status='completed').count(),
        'total_requests': DonationRequest.objects.count(),
    }
    return render(request, 'admin_panel/dashboard.html', {
        'stats': stats,
        'recent_donations': donations[:10],
        'recent_users': users.order_by('-date_joined')[:10],
    })


@login_required
def profile_view(request):
    if request.method == 'POST':
        form = ProfileUpdateForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect('profile')
    else:
        form = ProfileUpdateForm(instance=request.user)
    return render(request, 'users/profile.html', {'form': form})
