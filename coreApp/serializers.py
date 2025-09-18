from rest_framework import serializers
from django.contrib.auth import get_user_model
from django.utils.translation import gettext_lazy as _

User = get_user_model()

class UserSerializer(serializers.ModelSerializer):
    """Serializer for the User model"""
    class Meta:
        model = User
        fields = [
            'id', 'email', 'first_name', 'last_name', 'is_active',
            'is_staff', 'is_superuser', 'date_joined', 'last_login',
            'email_verified', 'email_verified_at', 'phone', 'date_of_birth',
            'profile_picture', 'bio'
        ]
        read_only_fields = [
            'id', 'is_staff', 'is_superuser', 'date_joined', 'last_login',
            'email_verified', 'email_verified_at'
        ]
        extra_kwargs = {
            'email': {'required': True},
            'password': {'write_only': True, 'required': False},
        }
    
    def create(self, validated_data):
        """Create a new user with encrypted password"""
        password = validated_data.pop('password', None)
        user = User(**validated_data)
        if password:
            user.set_password(password)
        user.save()
        return user
    
    def update(self, instance, validated_data):
        """Update a user, setting the password correctly if provided"""
        password = validated_data.pop('password', None)
        user = super().update(instance, validated_data)
        if password:
            user.set_password(password)
            user.save()
        return user

class UserProfileSerializer(serializers.ModelSerializer):
    """Serializer for the UserProfile model"""
    class Meta:
        model = User  # Using the same model since we're using a single User model
        fields = [
            'phone', 'date_of_birth', 'profile_picture', 'bio',
            'address', 'image', 'city', 'state', 'country', 'postal_code',
            'job_title', 'company', 'website', 'linkedin', 'twitter',
            'github', 'facebook', 'instagram', 'email_notifications',
            'newsletter_subscription'
        ]
        read_only_fields = ['user']

class UserActivitySerializer(serializers.ModelSerializer):
    """Serializer for the UserActivity model"""
    class Meta:
        model = User  # Adjust the model import if you have a separate UserActivity model
        fields = ['last_login', 'last_activity']
        read_only_fields = fields

class NotificationSerializer(serializers.ModelSerializer):
    """Serializer for the Notification model"""
    class Meta:
        model = User  # Adjust the model import if you have a separate Notification model
        fields = ['id', 'title', 'message', 'notification_type', 'is_read', 'created_at', 'read_at']
        read_only_fields = ['created_at', 'read_at']