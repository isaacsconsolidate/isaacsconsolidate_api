import os
import cloudinary
import cloudinary.uploader
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure Cloudinary
cloudinary.config(
    cloud_name=os.getenv('CLOUD_NAME'),
    api_key=os.getenv('CLOUD_API_KEY'),
    api_secret=os.getenv('CLOUD_API_SECRET')
)

def upload_image(image_path, folder=''):
    """
    Upload an image to Cloudinary
    :param image_path: Path to the local image file
    :param folder: Optional folder in Cloudinary
    :return: Upload response with URL and other details
    """
    try:
        response = cloudinary.uploader.upload(
            image_path,
            folder=folder,
            resource_type="auto"
        )
        print("\nUpload successful!")
        print(f"Public URL: {response['secure_url']}")
        print(f"Public ID: {response['public_id']}")
        return response
    except Exception as e:
        print(f"Error uploading image: {e}")
        return None

if __name__ == "__main__":
    # Example usage
    while True:
        image_path = input("\nEnter the full path to your image (or 'q' to quit): ").strip('"')
        if image_path.lower() == 'q':
            break
            
        if not os.path.exists(image_path):
            print(f"Error: The file '{image_path}' does not exist.")
            continue
            
        folder = input("Enter folder name (press Enter for root): ").strip()
        upload_image(image_path, folder if folder else '')
        break
