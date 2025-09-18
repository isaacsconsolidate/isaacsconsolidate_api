from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from django.conf import settings
from django.urls import reverse
from django.utils.http import urlsafe_base64_encode
from django.utils.encoding import force_bytes
from django.utils import timezone
from datetime import timedelta

def send_otp_email(email, otp, expires_in_minutes=10):
    """
    Send an OTP to the user's email address.
    
    Args:
        email (str): The recipient's email address
        otp (str): The OTP to send
        expires_in_minutes (int): Number of minutes until the OTP expires
    
    Returns:
        bool: True if email was sent successfully, False otherwise
    """
    subject = 'Your Verification Code'
    
    # Render the email template with the OTP
    html_message = render_to_string('emails/otp_email.html', {
        'otp': otp,
        'expires_in_minutes': expires_in_minutes,
    })
    
    # Create a plain text version of the email
    plain_message = strip_tags(html_message)
    
    try:
        send_mail(
            subject=subject,
            message=plain_message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[email],
            html_message=html_message,
            fail_silently=False,
        )
        return True
    except Exception as e:
        print(f"Error sending email: {e}")
        return False

def send_verification_email(user, request=None):
    """
    Send an email verification link to the user.
    
    Args:
        user: The user instance to send the verification email to
        request: The request object (optional, used to build absolute URLs)
    
    Returns:
        tuple: (success: bool, error: str or None)
    """
    # Generate verification token
    token = user.generate_verification_token()
    
    # Build verification URL
    uid = urlsafe_base64_encode(force_bytes(user.pk))
    verification_url = reverse('verify-email', kwargs={'uidb64': uid, 'token': token})
    
    if request:
        # If we have the request, build an absolute URL
        verification_url = request.build_absolute_uri(verification_url)
    else:
        # Fallback to relative URL if no request is available
        verification_url = f"{settings.FRONTEND_URL or ''}{verification_url}"
    
    # Calculate expiration time (24 hours from now)
    expires_at = timezone.now() + timedelta(hours=24)
    expires_str = expires_at.strftime("%B %d, %Y at %H:%M %Z")
    
    subject = 'Verify Your Email Address'
    
    # Render the email template with the verification link
    html_message = render_to_string('emails/verify_email.html', {
        'user': user,
        'verification_url': verification_url,
        'expires_at': expires_str,
    })
    
    # Create a plain text version of the email
    plain_message = f"""
    Please verify your email address by clicking the link below:
    
    {verification_url}
    
    This link will expire on {expires_str}.
    
    If you did not create an account, you can safely ignore this email.
    """.strip()
    
    try:
        send_mail(
            subject=subject,
            message=plain_message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
            html_message=html_message,
            fail_silently=False,
        )
        return True, None
    except Exception as e:
        error_msg = str(e)
        print(f"Error sending verification email: {error_msg}")
        return False, error_msg
