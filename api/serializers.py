from rest_framework import serializers
from django.contrib.auth import get_user_model
from donations.models import Donation
from ngo.models import DonationRequest

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'first_name', 'last_name',
                  'role', 'phone', 'city', 'state', 'organization_name',
                  'is_verified', 'date_joined')
        read_only_fields = ('id', 'date_joined', 'is_verified')


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)
    password2 = serializers.CharField(write_only=True, label='Confirm password')

    class Meta:
        model = User
        fields = ('username', 'email', 'password', 'password2', 'first_name',
                  'last_name', 'role', 'phone', 'organization_name')

    def validate(self, data):
        if data['password'] != data['password2']:
            raise serializers.ValidationError({'password': 'Passwords do not match.'})
        return data

    def create(self, validated_data):
        validated_data.pop('password2')
        password = validated_data.pop('password')
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        return user


class DonationSerializer(serializers.ModelSerializer):
    donor_name = serializers.SerializerMethodField()
    is_available = serializers.ReadOnlyField()
    display_quantity = serializers.ReadOnlyField()

    class Meta:
        model = Donation
        fields = (
            'id', 'donor', 'donor_name', 'title', 'food_type', 'description',
            'quantity', 'quantity_unit', 'display_quantity', 'expiry_time',
            'pickup_deadline', 'address', 'city', 'state', 'pincode',
            'latitude', 'longitude', 'image', 'status', 'is_refrigerated',
            'allergen_info', 'serving_size_notes', 'is_available',
            'created_at', 'updated_at'
        )
        read_only_fields = ('id', 'donor', 'status', 'created_at', 'updated_at')

    def get_donor_name(self, obj):
        return f"{obj.donor.first_name} {obj.donor.last_name}".strip() or obj.donor.username


class DonationRequestSerializer(serializers.ModelSerializer):
    donation_title = serializers.ReadOnlyField(source='donation.title')
    ngo_name = serializers.ReadOnlyField(source='ngo.username')

    class Meta:
        model = DonationRequest
        fields = (
            'id', 'donation', 'donation_title', 'ngo', 'ngo_name',
            'status', 'message', 'pickup_notes', 'estimated_pickup_time',
            'actual_pickup_time', 'people_served', 'feedback',
            'created_at', 'updated_at'
        )
        read_only_fields = ('id', 'ngo', 'created_at', 'updated_at')
