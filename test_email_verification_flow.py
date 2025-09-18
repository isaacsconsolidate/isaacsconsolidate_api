import requests
import json
import time
from urllib.parse import urljoin, parse_qs, urlparse
from getpass import getpass

# Configuration
BASE_URL = "http://localhost:8000/api"  # No trailing slash to prevent double slashes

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
    
    register_url = f"{BASE_URL}/auth/register/"
    response = requests.post(register_url, json=register_data)
    print_response(response, "Registration Response")
    
    if response.status_code != 201:
        print("Registration failed. Exiting.")
        return None, None
        
    print(f"Successfully registered user: {email}")
    return response.json(), password

def test_send_verification_email(email=None):
    print("\n=== Testing Verification Email Request ===")
    if not email:
        email = input("Enter email to send verification: ")
    
    verify_url = f"{BASE_URL}/auth/send-verification-email/"
    response = requests.post(verify_url, json={"email": email})
    print_response(response, "Verification Email Request Response")
    
    if response.status_code != 200:
        print("Failed to send verification email")
        return None
        
    print(f"Verification email has been sent to {email}")
    return response.json()

def test_verify_email(verification_url=None):
    print("\n=== Testing Email Verification ===")
    if not verification_url:
        print("To test email verification, you need to provide the verification URL from the email.")
        verification_url = input("Enter the full verification URL from the email: ")
    
    # Extract the path from the URL
    parsed_url = urlparse(verification_url)
    path = parsed_url.path
    
    # Make the request to the verification endpoint
    verify_url = urljoin(BASE_URL, path)
    response = requests.get(verify_url, allow_redirects=False)
    
    # Handle redirects
    if 300 <= response.status_code < 400:
        redirect_url = response.headers.get('Location', '')
        print(f"Redirecting to: {redirect_url}")
        response = requests.get(redirect_url)
    
    print_response(response, "Email Verification Response")
    return response.status_code == 200

def test_verification_status(email, token=None):
    print("\n=== Testing Verification Status ===")
    status_url = f"{BASE_URL}/auth/check-verification/"
    
    headers = {}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    
    # For unauthenticated check, we'll pass email as a query parameter
    if not token:
        status_url = f"{status_url}?email={email}"
    
    response = requests.get(status_url, headers=headers)
    print_response(response, "Verification Status")
    return response.status_code == 200

def test_login(email, password):
    print("\n=== Testing Login ===")
    login_url = f"{BASE_URL}/auth/token/"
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
    print("Django Email Verification Test Script")
    print("="*60)
    
    while True:
        print("\nChoose an option:")
        print("1. Test Complete Flow (Register → Send Verification Email → Verify Email)")
        print("2. Test Registration Only")
        print("3. Test Sending Verification Email")
        print("4. Test Verifying Email")
        print("5. Test Verification Status")
        print("6. Test Login")
        print("7. Exit")
        
        choice = input("\nEnter your choice (1-7): ")
        
        if choice == "1":
            # Test complete flow
            result, password = test_registration()
            if not result:
                continue
                
            email = result["user"]["email"]
            
            # First, try to login before verification (should fail)
            print("\n=== Testing Login Before Verification (Should Fail) ===")
            token = test_login(email, password)
            if token:
                print("Error: Login succeeded before email verification!")
                continue
                
            # Test sending verification email
            verify_response = test_send_verification_email(email)
            if not verify_response:
                continue
                
            # Get verification URL from user
            verification_url = input("Enter the verification URL from your email: ")
            
            # Test verifying email
            if test_verify_email(verification_url):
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
                print("❌ Email verification failed. Cannot proceed with login test.")
            
        elif choice == "2":
            test_registration()
            
        elif choice == "3":
            test_send_verification_email()
            
        elif choice == "4":
            test_verify_email()
            
        elif choice == "5":
            email = input("Enter email to check status: ")
            token = input("Enter access token (press Enter for unauthenticated check): ")
            if token.strip() == "":
                token = None
            test_verification_status(email, token)
            
        elif choice == "6":
            email = input("Enter email: ")
            password = get_user_input("Enter password: ", password=True)
            test_login(email, password)
            
        elif choice == "7":
            print("Exiting...")
            break
            
        else:
            print("Invalid choice. Please try again.")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nScript interrupted by user.")
