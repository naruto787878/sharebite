"""
Management command to seed sample data for development.
Usage: python manage.py seed_data
"""
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.utils import timezone
from datetime import timedelta
import random

User = get_user_model()


class Command(BaseCommand):
    help = 'Seed ShareBite with sample data for development'

    def handle(self, *args, **kwargs):
        self.stdout.write('🌱 Seeding ShareBite with sample data...\n')

        # Create donor users
        donors = []
        donor_data = [
            {'username': 'ramesh_kitchen', 'first_name': 'Ramesh', 'last_name': 'Kumar', 'city': 'Bengaluru'},
            {'username': 'spice_garden', 'first_name': 'Priya', 'last_name': 'Sharma', 'city': 'Mumbai'},
            {'username': 'hotel_delhi', 'first_name': 'Amit', 'last_name': 'Singh', 'city': 'Delhi'},
        ]
        for d in donor_data:
            user, created = User.objects.get_or_create(
                username=d['username'],
                defaults={**d, 'role': 'donor', 'email': f"{d['username']}@example.com"}
            )
            if created:
                user.set_password('password123')
                user.save()
            donors.append(user)
            if created:
                self.stdout.write(f'  ✅ Donor: {user.username}')

        # Create NGO users
        ngo_data = [
            {'username': 'feeding_india', 'first_name': 'Anjali', 'last_name': 'Nair', 'organization_name': 'Feeding India Foundation', 'city': 'Bengaluru'},
            {'username': 'roti_bank', 'first_name': 'Suresh', 'last_name': 'Patel', 'organization_name': 'Roti Bank NGO', 'city': 'Mumbai'},
        ]
        for d in ngo_data:
            user, created = User.objects.get_or_create(
                username=d['username'],
                defaults={**d, 'role': 'ngo', 'email': f"{d['username']}@example.com"}
            )
            if created:
                user.set_password('password123')
                user.save()
            if created:
                self.stdout.write(f'  ✅ NGO: {user.username}')

        # Create donations
        from donations.models import Donation
        food_items = [
            {'title': 'Leftover Biryani', 'food_type': 'cooked', 'quantity': 5, 'unit': 'kg', 'city': 'Bengaluru', 'lat': 12.9716, 'lng': 77.5946},
            {'title': 'Fresh Vegetables', 'food_type': 'fruits', 'quantity': 10, 'unit': 'kg', 'city': 'Mumbai', 'lat': 19.0760, 'lng': 72.8777},
            {'title': 'Dal and Rice', 'food_type': 'cooked', 'quantity': 20, 'unit': 'servings', 'city': 'Delhi', 'lat': 28.6139, 'lng': 77.2090},
            {'title': 'Bread and Buns', 'food_type': 'bakery', 'quantity': 50, 'unit': 'pieces', 'city': 'Bengaluru', 'lat': 12.9352, 'lng': 77.6245},
            {'title': 'Packed Snacks', 'food_type': 'packaged', 'quantity': 30, 'unit': 'packs', 'city': 'Mumbai', 'lat': 19.0330, 'lng': 72.8296},
        ]
        for i, item in enumerate(food_items):
            donor = donors[i % len(donors)]
            donation, created = Donation.objects.get_or_create(
                title=item['title'],
                donor=donor,
                defaults={
                    'food_type': item['food_type'],
                    'quantity': item['quantity'],
                    'quantity_unit': item['unit'],
                    'description': f"Sample donation: {item['title']}",
                    'expiry_time': timezone.now() + timedelta(hours=random.randint(4, 24)),
                    'address': '123 Sample Street',
                    'city': item['city'],
                    'state': 'Karnataka' if item['city'] == 'Bengaluru' else 'Maharashtra',
                    'pincode': '560001',
                    'latitude': item['lat'],
                    'longitude': item['lng'],
                    'status': 'pending',
                }
            )
            if created:
                self.stdout.write(f'  🍱 Donation: {donation.title} by {donor.username}')

        self.stdout.write('\n✅ Sample data seeded successfully!')
        self.stdout.write('📋 Test accounts (password: password123):')
        self.stdout.write('   Donors: ramesh_kitchen, spice_garden, hotel_delhi')
        self.stdout.write('   NGOs:   feeding_india, roti_bank')
        self.stdout.write('\n🚀 Visit http://127.0.0.1:8000 to explore!')
