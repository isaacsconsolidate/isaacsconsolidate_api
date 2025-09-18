from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from django.conf import settings
from django.contrib.auth import get_user_model
from django.utils import timezone
from django.core.exceptions import ValidationError
from django.utils.encoding import force_str
from django.utils.http import urlsafe_base64_decode
from django.shortcuts import render, redirect
from django.views.decorators.http import require_http_methods
from .serializers import UserSerializer
from .models import User
from .utils.email_utils import send_verification_email

User = get_user_model()

# Index view
@api_view(['GET'])
@permission_classes([AllowAny]) 
def index(request):
    return Response({'message': 'Setupcessful'})

# Register a new user and send OTP via email
@api_view(['POST'])
@permission_classes([AllowAny])
def register_user(request):
    """
    Register a new user and send verification email
    
    Request body should include:
    - email: User's email address (required)
    - password: User's password (required)
    - first_name: User's first name (optional)
    - last_name: User's last name (optional)
    
    Response includes:
    - success: Boolean indicating if registration was successful
    - user: Basic user information
    - message: Status message
    """
    # Validate email is not already in use
    email = request.data.get('email')
    if email and User.objects.filter(email__iexact=email).exists():
        return Response(
            {
                "success": False,
                "error": "A user with this email already exists",
                "error_code": "email_taken"
            },
            status=status.HTTP_400_BAD_REQUEST
        )
    
    # Create the user
    serializer = UserSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    # Create the user as active by default
    user = serializer.save(is_active=True)
    
    # Send verification email
    email_sent, error = send_verification_email(user, request)
    
    if not email_sent:
        # Log the error but don't fail the registration
        print(f"Error sending verification email: {error}")
    
    # Prepare response data
    response_data = {
        "success": True,
        "message": "Registration successful. Please check your email to verify your account.",
        "user": {
            "id": user.id,
            "email": user.email,
            "first_name": user.first_name,
            "last_name": user.last_name,
            "is_active": user.is_active,
            "email_verified": user.email_verified
        }
    }
    
    return Response(response_data, status=status.HTTP_201_CREATED)

# Send verification email
@api_view(['POST'])
@permission_classes([AllowAny])
def send_verification_email_view(request):
    """
    API endpoint to request a verification email.
    
    Request body can include:
    - email: (optional) Email to send verification to (if not provided, uses authenticated user's email)
    
    Response includes:
    - success: Boolean indicating if the request was successful
    - message: Human-readable message
    - email: The email the verification was sent to
    - expires_in: Number of seconds until the verification link expires
    - cooldown: Time in seconds until the user can request another verification email
    """
    email = request.data.get('email')
    
    # If email is not provided and user is authenticated, use their email
    if not email and request.user.is_authenticated:
        user = request.user
    else:
        if not email:
            return Response(
                {
                    "success": False,
                    "error": "Email is required when not authenticated",
                    "error_code": "email_required"
                },
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            return Response(
                {
                    "success": False,
                    "error": "User with this email does not exist",
                    "error_code": "user_not_found"
                },
                status=status.HTTP_404_NOT_FOUND
            )
    
    # Check if email is already verified
    if user.email_verified:
        return Response({
            "success": True,
            "message": "Email is already verified",
            "email_verified": True,
            "email": user.email
        })
    
    # Check if we should rate limit resend attempts (at least 1 minute between requests)
    if user.email_verification_sent_at:
        last_sent = user.email_verification_sent_at
        cooldown = 60  # 1 minute cooldown
        time_since_last = (timezone.now() - last_sent).total_seconds()
        
        if time_since_last < cooldown:
            remaining = int(cooldown - time_since_last)
            return Response(
                {
                    "success": False,
                    "error": f"Please wait {remaining} seconds before requesting another verification email",
                    "error_code": "rate_limited",
                    "retry_after": remaining
                },
                status=status.HTTP_429_TOO_MANY_REQUESTS
            )
    
    try:
        # Send verification email
        email_sent, error = send_verification_email(user, request)
        
        if not email_sent:
            return Response(
                {
                    "success": False,
                    "error": f"Failed to send verification email: {error}",
                    "error_code": "email_send_failed"
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
        
        # Calculate expiration time (24 hours from now)
        expires_in = (user.email_verification_expires - timezone.now()).total_seconds()
        
        return Response({
            "success": True,
            "message": "Verification email sent successfully",
            "email": user.email,
            "expires_in": int(expires_in),
            "cooldown": 60  # 60 seconds cooldown
        })
        
    except Exception as e:
        return Response(
            {
                "success": False,
                "error": str(e),
                "error_code": "server_error"
            },
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

# Verify email with token from link
from django.shortcuts import render
from django.views.decorators.http import require_http_methods

@require_http_methods(["GET"])
@permission_classes([AllowAny])
def verify_email(request, uidb64, token):
    """
    API endpoint to verify an email using a verification token from a link.
    
    This is typically accessed via a link in the verification email.
    
    URL parameters:
    - uidb64: Base64-encoded user ID
    - token: Verification token
    
    Returns:
    - On success: Renders a success page
    - On failure: Shows error message
    """
    context = {
        'frontend_url': settings.FRONTEND_URL or 'http://localhost:8000',
        'success': False,
        'email': '',
        'error': ''
    }
    
    try:
        # Decode user ID
        uid = force_str(urlsafe_base64_decode(uidb64))
        user = User.objects.get(pk=uid)
        context['email'] = user.email
        
        # Verify the token
        if user.verify_email_token(token):
            context['success'] = True
            return render(request, 'emails/verification_success.html', context)
        else:
            # Token is invalid or expired
            context['error'] = 'The verification link is invalid or has expired.'
            
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        # Invalid user ID or user doesn't exist
        context['error'] = 'Invalid verification link. Please request a new one.'
    except Exception as e:
        # Other errors
        print(f"Error verifying email: {str(e)}")
        context['error'] = 'An error occurred while verifying your email. Please try again.'
    
    # If we get here, there was an error
    return render(request, 'emails/verification_error.html', context, status=400)

# Check verification status
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def check_verification_status(request):
    """
    API endpoint to check a user's email verification status.
    Returns detailed information about the verification status.
    """
    user = request.user
    
    response_data = {
        "success": True,
        "email_verified": user.email_verified,
        "email": user.email,
        "user_id": user.id,
        "verification_status": "verified" if user.email_verified else "pending"
    }
    
    # Add more details if email is not verified
    if not user.email_verified:
        response_data.update({
            "verification_sent_at": user.email_verification_sent_at,
            "verification_expires": user.email_verification_expires,
            "can_resend_verification": True  # Can always request a new verification email
        })
    
    return Response(response_data)