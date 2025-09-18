from django.urls import path
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)
from . import views

urlpatterns = [
    # Your existing URLs
    path('', views.index, name='index'),
    
    # Authentication URLs
    path('auth/register/', views.register_user, name='register'),
    path('auth/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('auth/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    
    # Email Verification URLs
    path('auth/send-verification-email/', views.send_verification_email_view, name='send_verification_email'),
    path('auth/verify-email/<str:uidb64>/<str:token>/', views.verify_email, name='verify-email'),
    path('auth/check-verification/', views.check_verification_status, name='check_verification'),
]
