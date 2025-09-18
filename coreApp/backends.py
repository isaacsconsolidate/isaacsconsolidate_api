from django.contrib.auth import get_user_model
from django.contrib.auth.backends import ModelBackend

class EmailVerificationBackend(ModelBackend):
    """
    Custom authentication backend that enforces email verification.
    """
    def authenticate(self, request, username=None, password=None, **kwargs):
        UserModel = get_user_model()
        try:
            user = UserModel._default_manager.get(email=username)
            
            # Check if the user has verified their email
            if not user.email_verified:
                return None
                
            # Check the password
            if user.check_password(password):
                return user
        except UserModel.DoesNotExist:
            # Run the default password hasher once to reduce the timing difference
            # between an existing and a non-existing user (security)
            UserModel().set_password(password)
        return None
    
    def get_user(self, user_id):
        UserModel = get_user_model()
        try:
            user = UserModel._default_manager.get(pk=user_id)
            return user if user.is_active and user.email_verified else None
        except UserModel.DoesNotExist:
            return None
