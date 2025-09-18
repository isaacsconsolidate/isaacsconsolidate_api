from django.db import models
from django.contrib.auth.models import AbstractUser, BaseUserManager, Group, Permission
from django.utils.translation import gettext_lazy as _
from django.conf import settings
from django.utils import timezone
from cloudinary.models import CloudinaryField

class UserManager(BaseUserManager):
    """Custom user model manager where email is the unique identifier"""
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError(_('The Email must be set'))
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)

        if extra_fields.get('is_staff') is not True:
            raise ValueError(_('Superuser must have is_staff=True.'))
        if extra_fields.get('is_superuser') is not True:
            raise ValueError(_('Superuser must have is_superuser=True.'))
        return self.create_user(email, password, **extra_fields)

class User(AbstractUser):
    """Custom user model that uses email as the username field"""
    username = None
    email = models.EmailField(_('email address'), unique=True)
    
    # Additional fields
    phone = models.CharField(_('phone number'), max_length=20, blank=True)
    date_of_birth = models.DateField(_('date of birth'), null=True, blank=True)
    profile_picture = CloudinaryField(
        'image',
        folder='isaacs_consolidated/users/profile_pictures/',
        transformation={
            'width': 400,
            'height': 400,
            'crop': 'fill',
            'gravity': 'face',
            'quality': 'auto',
            'fetch_format': 'auto'
        },
        format='jpg',
        blank=True,
        null=True
    )
    bio = models.TextField(_('about me'), blank=True)
    
    # Email verification
    email_verified = models.BooleanField(_('email verified'), default=False)
    email_verified_at = models.DateTimeField(null=True, blank=True)
    email_verification_token = models.CharField(max_length=64, blank=True, null=True, unique=True)
    email_verification_sent_at = models.DateTimeField(null=True, blank=True)
    email_verification_expires = models.DateTimeField(null=True, blank=True)
    
    # Password reset
    password_reset_token = models.CharField(max_length=100, blank=True)
    password_reset_sent_at = models.DateTimeField(null=True, blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    last_login = models.DateTimeField(_('last login'), auto_now=True)
    
    # Set email as the username field
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['first_name', 'last_name']
    
    # Add related_name to avoid clashes with auth.User
    groups = models.ManyToManyField(
        'auth.Group',
        verbose_name=_('groups'),
        blank=True,
        help_text=_('The groups this user belongs to.'),
        related_name='coreapp_user_set',
        related_query_name='coreapp_user',
    )
    user_permissions = models.ManyToManyField(
        'auth.Permission',
        verbose_name=_('user permissions'),
        blank=True,
        help_text=_('Specific permissions for this user.'),
        related_name='coreapp_user_set',
        related_query_name='coreapp_user',
    )
    
    objects = UserManager()
    
    class Meta:
        verbose_name = _('user')
        verbose_name_plural = _('users')
        ordering = ['-date_joined']
    
    def __str__(self):
        return self.email
    
    def get_full_name(self):
        """Return the first_name plus the last_name, with a space in between."""
        full_name = f"{self.first_name} {self.last_name}"
        return full_name.strip()
    
    def get_short_name(self):
        """Return the short name for the user."""
        return self.first_name or self.email.split('@')[0]
    
    def generate_verification_token(self):
        """Generate a secure token for email verification."""
        import secrets
        import hashlib
        from django.utils import timezone
        from datetime import timedelta
        
        # Generate a secure random token
        token = secrets.token_urlsafe(32)
        # Create a hash of the token for storage
        token_hash = hashlib.sha256(token.encode()).hexdigest()
        
        # Set the token and expiration (24 hours from now)
        self.email_verification_token = token_hash
        self.email_verification_sent_at = timezone.now()
        self.email_verification_expires = timezone.now() + timedelta(hours=24)
        self.save(update_fields=['email_verification_token', 'email_verification_sent_at', 'email_verification_expires'])
        
        return token
    
    def verify_email_token(self, token):
        """Verify the email verification token and mark email as verified if valid."""
        import hashlib
        from django.utils import timezone
        
        # Check if token is expired
        if not self.email_verification_token or not self.email_verification_expires:
            return False
            
        if timezone.now() > self.email_verification_expires:
            return False
            
        # Verify the token
        token_hash = hashlib.sha256(token.encode()).hexdigest()
        if token_hash != self.email_verification_token:
            return False
            
        # Mark as verified
        self.email_verified = True
        self.email_verified_at = timezone.now()
        self.email_verification_token = None  # Invalidate the token after use
        self.save(update_fields=['email_verified', 'email_verified_at', 'email_verification_token'])
        
        return True
    
    def generate_otp(self):
        """Generate a 6-digit OTP and set its expiration time (10 minutes from now)."""
        import random
        self.email_verification_otp = ''.join([str(random.randint(0, 9)) for _ in range(6)])
        self.email_verification_otp_expires = timezone.now() + timezone.timedelta(minutes=10)
        self.save(update_fields=['email_verification_otp', 'email_verification_otp_expires', 'updated_at'])
        return self.email_verification_otp
    
    def verify_otp(self, otp):
        """Verify if the provided OTP is valid and not expired."""
        if not all([otp, self.email_verification_otp, self.email_verification_otp_expires]):
            return False
            
        if timezone.now() > self.email_verification_otp_expires:
            return False
            
        is_valid = otp == self.email_verification_otp
        if is_valid:
            self.email_verification_otp = None
            self.email_verification_otp_expires = None
            self.email_verified = True
            self.email_verified_at = timezone.now()
            self.save(update_fields=[
                'email_verification_otp',
                'email_verification_otp_expires',
                'email_verified',
                'email_verified_at',
                'updated_at'
            ])
        return is_valid
    
    def verify_email(self):
        """Mark the user's email as verified (for backward compatibility)."""
        self.email_verified = True
        self.email_verified_at = timezone.now()
        self.save(update_fields=['email_verified', 'email_verified_at', 'updated_at'])

class UserProfile(models.Model):
    """Extended user profile information"""
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='profile')
    
    # Contact Information
    phone_alt = models.CharField(_('alternate phone'), max_length=20, blank=True)
    address = models.TextField(_('address'), blank=True)
    city = models.CharField(_('city'), max_length=100, blank=True)
    state = models.CharField(_('state/province'), max_length=100, blank=True)
    country = models.CharField(_('country'), max_length=100, blank=True)
    postal_code = models.CharField(_('postal code'), max_length=20, blank=True)
    image = CloudinaryField('image', blank=True, null=True)
    
    # Professional Information
    job_title = models.CharField(_('job title'), max_length=100, blank=True)
    company = models.CharField(_('company'), max_length=100, blank=True)
    website = models.URLField(_('website'), blank=True)
    
    # Social Media
    linkedin = models.URLField(_('LinkedIn profile'), blank=True)
    twitter = models.URLField(_('Twitter profile'), blank=True)
    github = models.URLField(_('GitHub profile'), blank=True)
    facebook = models.URLField(_('Facebook profile'), blank=True)
    instagram = models.URLField(_('Instagram profile'), blank=True)
    
    # Preferences
    email_notifications = models.BooleanField(_('email notifications'), default=True)
    newsletter_subscription = models.BooleanField(_('newsletter subscription'), default=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = _('user profile')
        verbose_name_plural = _('user profiles')
    
    def __str__(self):
        return f"{self.user.get_full_name()}'s Profile"

class UserActivity(models.Model):
    """Track user activity and login history"""
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='activities')
    ip_address = models.GenericIPAddressField(_('IP address'), null=True, blank=True)
    user_agent = models.TextField(_('user agent'), blank=True)
    action = models.CharField(_('action'), max_length=100)
    details = models.JSONField(_('details'), default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = _('user activity')
        verbose_name_plural = _('user activities')
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.user.email} - {self.action} at {self.created_at}"

class Notification(models.Model):
    """System notifications for users"""
    NOTIFICATION_TYPES = [
        ('info', 'Information'),
        ('success', 'Success'),
        ('warning', 'Warning'),
        ('error', 'Error'),
    ]
    
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='notifications')
    title = models.CharField(_('title'), max_length=200)
    message = models.TextField(_('message'))
    notification_type = models.CharField(_('type'), max_length=10, choices=NOTIFICATION_TYPES, default='info')
    is_read = models.BooleanField(_('is read'), default=False)
    action_url = models.URLField(_('action URL'), blank=True)
    action_text = models.CharField(_('action text'), max_length=50, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    read_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = _('notification')
        verbose_name_plural = _('notifications')
    
    def __str__(self):
        return self.title
    
    def mark_as_read(self, save=True):
        """Mark the notification as read"""
        if not self.is_read:
            self.is_read = True
            self.read_at = timezone.now()
            if save:
                self.save(update_fields=['is_read', 'read_at'])
    
    def mark_as_unread(self, save=True):
        """Mark the notification as unread"""
        if self.is_read:
            self.is_read = False
            self.read_at = None
            if save:
                self.save(update_fields=['is_read', 'read_at'])
