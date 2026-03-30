from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.db.models import Q
from donations.models import Donation
from .models import DonationRequest


@login_required
def ngo_dashboard_view(request):
    if not request.user.is_ngo and not request.user.is_admin_user:
        messages.error(request, 'Access denied. NGO account required.')
        return redirect('dashboard')

    my_requests = DonationRequest.objects.filter(
        ngo=request.user
    ).select_related('donation', 'donation__donor').order_by('-created_at')

    available_donations = Donation.objects.filter(
        status='pending',
        expiry_time__gt=timezone.now()
    ).exclude(
        requests__ngo=request.user
    ).select_related('donor').order_by('-created_at')

    city_filter = request.GET.get('city', '')
    if city_filter:
        available_donations = available_donations.filter(city__icontains=city_filter)

    stats = {
        'total_requests': my_requests.count(),
        'accepted': my_requests.filter(status='accepted').count(),
        'completed': my_requests.filter(status='completed').count(),
        'pending': my_requests.filter(status='pending').count(),
    }

    return render(request, 'ngo/dashboard.html', {
        'my_requests': my_requests[:10],
        'available_donations': available_donations[:20],
        'stats': stats,
        'city_filter': city_filter,
    })


@login_required
def accept_donation_view(request, pk):
    if not request.user.is_ngo:
        messages.error(request, 'Only NGOs can accept donations.')
        return redirect('dashboard')

    donation = get_object_or_404(Donation, pk=pk, status='pending')

    # Check already requested
    if DonationRequest.objects.filter(donation=donation, ngo=request.user).exists():
        messages.warning(request, 'You have already requested this donation.')
        return redirect('ngo_dashboard')

    message = request.POST.get('message', '')
    estimated_time = request.POST.get('estimated_pickup_time')

    req = DonationRequest.objects.create(
        donation=donation,
        ngo=request.user,
        status='accepted',
        message=message,
    )
    if estimated_time:
        from django.utils.dateparse import parse_datetime
        req.estimated_pickup_time = parse_datetime(estimated_time)
        req.save()

    # Update donation status
    donation.status = 'accepted'
    donation.save()

    messages.success(request, f'You accepted "{donation.title}". Please pick it up on time! 🚗')
    return redirect('ngo_dashboard')


@login_required
def mark_picked_view(request, pk):
    req = get_object_or_404(DonationRequest, pk=pk, ngo=request.user)
    req.status = 'picked'
    req.actual_pickup_time = timezone.now()
    req.save()
    req.donation.status = 'picked'
    req.donation.save()
    messages.success(request, 'Marked as picked up!')
    return redirect('ngo_dashboard')


@login_required
def mark_completed_view(request, pk):
    req = get_object_or_404(DonationRequest, pk=pk, ngo=request.user)
    people_served = request.POST.get('people_served')
    feedback = request.POST.get('feedback', '')
    req.status = 'completed'
    req.feedback = feedback
    if people_served:
        req.people_served = int(people_served)
    req.save()
    req.donation.status = 'completed'
    req.donation.save()
    messages.success(request, 'Donation marked as completed. Thank you for your service! 🙏')
    return redirect('ngo_dashboard')


@login_required
def reject_donation_view(request, pk):
    req = get_object_or_404(DonationRequest, pk=pk, ngo=request.user)
    req.status = 'rejected'
    req.save()
    # Revert donation to pending
    req.donation.status = 'pending'
    req.donation.save()
    messages.info(request, 'Donation request rejected.')
    return redirect('ngo_dashboard')


@login_required
def nearby_donations_view(request):
    """View nearby donations with optional location filter."""
    city = request.GET.get('city', request.user.city)
    donations = Donation.objects.filter(
        status='pending',
        expiry_time__gt=timezone.now()
    ).select_related('donor')

    if city:
        donations = donations.filter(city__icontains=city)

    return render(request, 'ngo/nearby.html', {
        'donations': donations,
        'city': city,
    })
