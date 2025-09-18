import secrets
import string
from datetime import timedelta
from django.utils import timezone
from django.conf import settings
from django.core.mail import send_mail

def generate_token(length=32):
    """Generate a secure random token"""
    alphabet = string.ascii_letters + string.digits
    return ''.join(secrets.choice(alphabet) for _ in range(length))

def send_verification_email(user, frontend_verify_url):
    """
    Generate verification token and return the full verification URL
    The frontend should handle the actual email sending
    """
    # Generate a new token
    token = generate_token()
    user.email_verification_token = token
    user.email_verification_sent_at = timezone.now()
    user.save(update_fields=['email_verification_token', 'email_verification_sent_at'])
    
    # Return the full verification URL for the frontend to use in their email
    verification_url = f"{frontend_verify_url}?user_id={user.id}&token={token}"
    return verification_url

def verify_email_token(user_id, token):
    """
    Verify the email token and update user
    Returns: (success: bool, message: str)
    """
    from .models import User
    
    try:
        user = User.objects.get(
            id=user_id,
            email_verification_token=token,
            email_verified=False
        )
        
        # Check if token is expired (24 hours)
        token_expiry = user.email_verification_sent_at + timedelta(hours=24)
        if timezone.now() > token_expiry:
            return False, "Verification link has expired. Please request a new one."
        
        # Update user
        user.email_verified = True
        user.email_verified_at = timezone.now()
        user.email_verification_token = None
        user.save(update_fields=[
            'email_verified', 
            'email_verified_at', 
            'email_verification_token',
            'updated_at'
        ])
        
        return True, "Email verified successfully!"
        
    except User.DoesNotExist:
        return False, "Invalid verification link. Please request a new one."
