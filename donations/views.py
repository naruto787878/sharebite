from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.db.models import Q
from .models import Donation
from .forms import DonationForm


def donation_list_view(request):
    """Public list of available donations."""
    donations = Donation.objects.filter(
        status='pending',
        expiry_time__gt=timezone.now()
    ).select_related('donor')

    # Filtering
    food_type = request.GET.get('food_type')
    city = request.GET.get('city')
    search = request.GET.get('q')

    if food_type:
        donations = donations.filter(food_type=food_type)
    if city:
        donations = donations.filter(city__icontains=city)
    if search:
        donations = donations.filter(
            Q(title__icontains=search) |
            Q(description__icontains=search) |
            Q(food_type__icontains=search)
        )

    return render(request, 'donations/list.html', {
        'donations': donations,
        'food_types': Donation.FOOD_TYPE_CHOICES,
    })


def donation_detail_view(request, pk):
    donation = get_object_or_404(Donation, pk=pk)
    return render(request, 'donations/detail.html', {'donation': donation})


@login_required
def add_donation_view(request):
    if not request.user.is_donor and not request.user.is_admin_user:
        messages.error(request, 'Only donors can add donations.')
        return redirect('dashboard')

    if request.method == 'POST':
        form = DonationForm(request.POST, request.FILES)
        if form.is_valid():
            donation = form.save(commit=False)
            donation.donor = request.user
            donation.save()
            messages.success(request, 'Donation added successfully! NGOs near you will be notified. 🙏')
            return redirect('donor_dashboard')
        else:
            messages.error(request, 'Please fix the errors below.')
    else:
        # Pre-fill location from user profile
        form = DonationForm(initial={
            'city': request.user.city,
            'state': request.user.state,
            'pincode': request.user.pincode,
            'address': request.user.address,
        })

    return render(request, 'donations/add.html', {'form': form})


@login_required
def edit_donation_view(request, pk):
    donation = get_object_or_404(Donation, pk=pk, donor=request.user)
    if donation.status != 'pending':
        messages.error(request, 'Cannot edit a donation that is already accepted or completed.')
        return redirect('donor_dashboard')

    if request.method == 'POST':
        form = DonationForm(request.POST, request.FILES, instance=donation)
        if form.is_valid():
            form.save()
            messages.success(request, 'Donation updated successfully!')
            return redirect('donor_dashboard')
    else:
        form = DonationForm(instance=donation)

    return render(request, 'donations/edit.html', {'form': form, 'donation': donation})


@login_required
def cancel_donation_view(request, pk):
    donation = get_object_or_404(Donation, pk=pk, donor=request.user)
    if donation.status == 'pending':
        donation.status = 'cancelled'
        donation.save()
        messages.success(request, 'Donation cancelled.')
    return redirect('donor_dashboard')
