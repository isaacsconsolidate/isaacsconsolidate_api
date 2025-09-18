from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.utils.translation import gettext_lazy as _
from django.utils.html import format_html
from .models import User, UserProfile, UserActivity, Notification

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ('email', 'first_name', 'last_name', 'is_staff', 'email_verified')
    list_filter = ('is_staff', 'is_superuser', 'is_active', 'email_verified')
    search_fields = ('email', 'first_name', 'last_name')
    ordering = ('email',)
    
    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        (_('Personal info'), {'fields': ('first_name', 'last_name', 'phone', 'date_of_birth', 'profile_picture', 'bio')}),
        (_('Email Verification'), {
            'fields': (
                'email_verified', 
                'email_verified_at',
                'email_verification_token',
                'email_verification_expires',
                'email_verification_sent_at'
            )
        }),
        (_('Password Reset'), {'fields': ('password_reset_token', 'password_reset_sent_at')}),
        (_('Permissions'), {
            'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions'),
        }),
        (_('Important dates'), {'fields': ('last_login', 'date_joined', 'created_at', 'updated_at')}),
    )
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'password1', 'password2'),
        }),
    )
    readonly_fields = (
        'created_at', 'updated_at', 'email_verified_at', 'password_reset_sent_at', 
        'last_login', 'date_joined', 'email_verification_expires', 'email_verification_sent_at',
        'email_verification_token'
    )

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'job_title', 'company', 'city', 'country', 'image_preview')
    readonly_fields = ('created_at', 'updated_at', 'image_preview')
    
    def image_preview(self, obj):
        if obj.image:
            try:
                # For Cloudinary, we can use the public_id or the URL directly
                if hasattr(obj.image, 'url') and 'cloudinary' in obj.image.url:
                    return format_html('<img src="{}" style="max-height: 50px; max-width: 50px;" />'.format(obj.image.url))
                # Fallback for local files
                return format_html('<img src="{}" style="max-height: 50px; max-width: 50px;" />'.format(obj.image.url))
            except Exception as e:
                return f"Image (Error: {str(e)})"
        return "No Image"
    image_preview.short_description = 'Preview'
    list_filter = ('country', 'state', 'city')
    search_fields = ('user__email', 'user__first_name', 'user__last_name', 'company', 'job_title')
    raw_id_fields = ('user',)
    
    fieldsets = (
        (_('User'), {'fields': ('user',)}),
        (_('Contact Information'), {
            'fields': ('phone_alt', 'address', 'city', 'state', 'country', 'postal_code', 'image')
        }),
        (_('Professional Information'), {
            'fields': ('job_title', 'company', 'website')
        }),
        (_('Social Media'), {
            'fields': ('linkedin', 'twitter', 'github', 'facebook', 'instagram')
        }),
        (_('Preferences'), {
            'fields': ('email_notifications', 'newsletter_subscription')
        }),
        (_('Metadata'), {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    readonly_fields = ('created_at', 'updated_at')

@admin.register(UserActivity)
class UserActivityAdmin(admin.ModelAdmin):
    list_display = ('user', 'action', 'ip_address', 'created_at')
    list_filter = ('action', 'created_at')
    search_fields = ('user__email', 'user__first_name', 'user__last_name', 'action', 'ip_address')
    readonly_fields = ('user', 'ip_address', 'user_agent', 'action', 'details', 'created_at')
    date_hierarchy = 'created_at'
    
    def has_add_permission(self, request):
        return False  # Prevent manual adding of activity logs

@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ('title', 'user', 'notification_type', 'is_read', 'created_at')
    list_filter = ('notification_type', 'is_read', 'created_at')
    search_fields = ('user__email', 'title', 'message')
    list_editable = ('is_read',)
    readonly_fields = ('created_at', 'read_at')
    date_hierarchy = 'created_at'
    
    fieldsets = (
        (None, {
            'fields': ('user', 'title', 'message', 'notification_type')
        }),
        (_('Action'), {
            'fields': ('action_url', 'action_text')
        }),
        (_('Status'), {
            'fields': ('is_read', 'read_at')
        }),
        (_('Metadata'), {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['mark_as_read', 'mark_as_unread']
    
    def mark_as_read(self, request, queryset):
        updated = queryset.update(is_read=True)
        self.message_user(request, f"Marked {updated} notifications as read.")
    mark_as_read.short_description = "Mark selected notifications as read"
    
    def mark_as_unread(self, request, queryset):
        updated = queryset.update(is_read=False)
        self.message_user(request, f"Marked {updated} notifications as unread.")
    mark_as_unread.short_description = "Mark selected notifications as unread"
