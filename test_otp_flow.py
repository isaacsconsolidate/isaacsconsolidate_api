import requests
import json
import time
from urllib.parse import urljoin
from getpass import getpass

# Configuration
BASE_URL = "http://localhost:8000"  # No trailing slash to prevent double /api/

# Helper function to print formatted responses
def print_response(response, title):
    print(f"\n{'='*50}")
    print(f"{title}")
    print(f"Status Code: {response.status_code}")
    try:
        print(json.dumps(response.json(), indent=2))
    except:
        print(response.text)
    print("="*50 + "\n")

def get_user_input(prompt, password=False):
    """Helper function to get user input, optionally hiding sensitive data."""
    if password:
        return getpass(prompt)
    return input(prompt)

def test_registration():
    print("\n=== Testing User Registration ===")
    email = input("Enter email for registration: ")
    password = get_user_input("Enter password: ", password=True)
    first_name = input("Enter first name: ")
    last_name = input("Enter last name: ")
    
    register_data = {
        "email": email,
        "password": password,
        "first_name": first_name,
        "last_name": last_name
    }
    
    register_url = urljoin(BASE_URL, "auth/register/")
    response = requests.post(register_url, json=register_data)
    print_response(response, "Registration Response")
    
    if response.status_code != 201:
        print("Registration failed. Exiting.")
        return None
        
    print(f"Successfully registered user: {email}")
    return response.json()

def test_send_otp(email=None):
    print("\n=== Testing OTP Request ===")
    if not email:
        email = input("Enter email to send OTP: ")
    
    otp_url = urljoin(BASE_URL, "auth/send-otp/")
    response = requests.post(otp_url, json={"email": email})
    print_response(response, "OTP Request Response")
    
    if response.status_code != 200:
        print("Failed to request OTP")
        return None
        
    print(f"OTP has been sent to {email}")
    return response.json()

def test_verify_otp(email=None):
    print("\n=== Testing OTP Verification ===")
    if not email:
        email = input("Enter email to verify: ")
    otp = input("Enter the OTP you received: ")
    
    verify_url = urljoin(BASE_URL, "auth/verify-otp/")
    response = requests.post(verify_url, json={
        "email": email,
        "otp": otp
    })
    
    print_response(response, "OTP Verification Response")
    return response.status_code == 200

def test_verification_status(email, token=None):
    print("\n=== Testing Verification Status ===")
    status_url = urljoin(BASE_URL, f"auth/verify-status/?email={email}")
    
    headers = {}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    
    response = requests.get(status_url, headers=headers)
    print_response(response, "Verification Status")
    return response.status_code == 200

def test_login(email, password):
    print("\n=== Testing Login ===")
    login_url = urljoin(BASE_URL, "auth/token/")
    try:
        response = requests.post(login_url, json={
            "email": email,
            "password": password
        })
        
        print_response(response, "Login Response")
        
        if response.status_code == 200:
            return response.json().get("access")
        elif response.status_code == 401:
            error_msg = response.json().get("detail", "Invalid credentials")
            print(f"❌ Login failed: {error_msg}")
        else:
            print(f"❌ Unexpected status code: {response.status_code}")
            print(f"Response: {response.text}")
    except Exception as e:
        print(f"❌ Error during login: {str(e)}")
    
    return None

def main():
    print("\n" + "="*60)
    print("Django OTP Email Verification Test Script")
    print("="*60)
    
    while True:
        print("\nChoose an option:")
        print("1. Test Complete Flow (Register → Send OTP → Verify OTP)")
        print("2. Test Registration Only")
        print("3. Test Sending OTP")
        print("4. Test Verifying OTP")
        print("5. Test Verification Status")
        print("6. Exit")
        
        choice = input("\nEnter your choice (1-6): ")
        
        if choice == "1":
            # Test complete flow
            result = test_registration()
            if not result:
                continue
                
            email = result["user"]["email"]
            password = input("Enter your password for login test: ")
            
            # First, try to login before verification (should fail)
            print("\n=== Testing Login Before Verification (Should Fail) ===")
            token = test_login(email, password)
            if token:
                print("Error: Login succeeded before email verification!")
                continue
                
            # Test sending OTP
            otp_response = test_send_otp(email)
            if not otp_response:
                continue
                
            # Get OTP from user
            otp = input("Enter the OTP sent to your email: ")
            
            # Test verifying OTP
            if test_verify_otp(email):
                # Test login after verification
                print("\n=== Testing Login After Verification (Should Succeed) ===")
                token = test_login(email, password)
                if token:
                    print("✅ Login successful after verification!")
                    # Test verification status with token
                    test_verification_status(email, token)
                else:
                    print("❌ Login failed after verification!")
            else:
                print("❌ OTP verification failed. Cannot proceed with login test.")
            
        elif choice == "2":
            test_registration()
            
        elif choice == "3":
            test_send_otp()
            
        elif choice == "4":
            test_verify_otp()
            
        elif choice == "5":
            email = input("Enter email to check status: ")
            token = input("Enter access token (press Enter for unauthenticated check): ")
            if token.strip() == "":
                token = None
            test_verification_status(email, token)
            
        elif choice == "6":
            print("Exiting...")
            break
            
        else:
            print("Invalid choice. Please try again.")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nScript interrupted by user.")
    except Exception as e:
        print(f"\nAn error occurred: {str(e)}")

# This section is not needed as it's already handled in the main function
print_response(response, "Check Status (Unauthenticated)")

# Get JWT token for authentication
print("Authenticating to get JWT token...")
auth_data = {
    "email": user_email,
    "password": register_data["password"]
}
token_url = urljoin(BASE_URL, "auth/token/")
response = requests.post(token_url, json=auth_data)
print_response(response, "Authentication Response")

if response.status_code != 200:
    print("Authentication failed. Cannot check verification status.")
    exit(1)

# Extract the access token
token = response.json()["access"]
headers = {"Authorization": f"Bearer {token}"}

# Now try with authentication
print("Checking status with authentication...")
response = requests.get(check_status_url, headers=headers)
print_response(response, "Check Status (Authenticated)")

print("\n🎉 OTP Verification Flow Test Complete!")
