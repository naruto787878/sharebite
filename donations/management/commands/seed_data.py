from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.utils import timezone
from datetime import timedelta
import random

User = get_user_model()

class Command(BaseCommand):
    help = 'Seed ShareBite with sample data'

    def handle(self, *args, **kwargs):
        self.stdout.write('🌱 Seeding sample data...')
        donors, ngos = [], []

        for d in [
            {'username':'ramesh_kitchen','first_name':'Ramesh','last_name':'Kumar','city':'Bengaluru'},
            {'username':'spice_garden','first_name':'Priya','last_name':'Sharma','city':'Mumbai'},
        ]:
            u, created = User.objects.get_or_create(username=d['username'], defaults={**d,'role':'donor','email':f"{d['username']}@demo.com"})
            if created: u.set_password('password123'); u.save(); self.stdout.write(f'  ✅ Donor: {u.username}')
            donors.append(u)

        for d in [
            {'username':'feeding_india','first_name':'Anjali','last_name':'Nair','organization_name':'Feeding India','city':'Bengaluru'},
        ]:
            u, created = User.objects.get_or_create(username=d['username'], defaults={**d,'role':'ngo','email':f"{d['username']}@demo.com"})
            if created: u.set_password('password123'); u.save(); self.stdout.write(f'  ✅ NGO: {u.username}')

        from donations.models import Donation
        items = [
            ('Leftover Biryani','cooked',5,'kg','Bengaluru',12.9716,77.5946),
            ('Fresh Vegetables','fruits',10,'kg','Mumbai',19.0760,72.8777),
            ('Bread and Buns','bakery',50,'pieces','Bengaluru',12.9352,77.6245),
        ]
        for i,(title,ftype,qty,unit,city,lat,lng) in enumerate(items):
            donor = donors[i % len(donors)]
            don, created = Donation.objects.get_or_create(title=title, donor=donor, defaults={
                'food_type':ftype,'quantity':qty,'quantity_unit':unit,
                'description':f'Fresh {title} available for pickup',
                'expiry_time':timezone.now()+timedelta(hours=random.randint(4,12)),
                'address':'123 Sample Street','city':city,'state':'Karnataka','pincode':'560001',
                'latitude':lat,'longitude':lng,'status':'pending',
            })
            if created: self.stdout.write(f'  🍱 {title}')

        self.stdout.write('\n✅ Done! Passwords: password123')
        self.stdout.write('Donors: ramesh_kitchen, spice_garden')
        self.stdout.write('NGOs:   feeding_india')
