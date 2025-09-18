import os
import sys
import django
from django.core.files.uploadedfile import SimpleUploadedFile
from io import BytesIO
from PIL import Image

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'isaacsconsolidated_api.settings')
django.setup()

def test_image_upload():
    try:
        from django.contrib.auth import get_user_model
        from blog.models import Category, Post
        from django.utils import timezone
        
        print("\n=== Testing Image Upload ===")
        
        # Get or create test user
        User = get_user_model()
        user = User.objects.filter(email='test@example.com').first()
        if not user:
            print("❌ Test user not found. Please run test_blog_post.py first.")
            return
        
        # Get or create test category
        category, _ = Category.objects.get_or_create(
            name='Test Category',
            defaults={'description': 'A test category'}
        )
        
        # Create a test image in memory
        image = Image.new('RGB', (100, 100), color='red')
        image_io = BytesIO()
        image.save(image_io, format='JPEG')
        
        # Create a test file
        test_image = SimpleUploadedFile(
            'test.jpg',
            image_io.getvalue(),
            content_type='image/jpeg'
        )
        
        # Create a test blog post with image
        print("\nCreating test blog post with image...")
        post = Post(
            title='Test Post with Image',
            slug='test-post-with-image',
            author=user,
            category=category,
            content='This is a test post with an image.',
            status='draft',
            publish_date=timezone.now() + timezone.timedelta(days=1),
            featured_image=test_image
        )
        
        # Try to save with image
        post.save()
        print(f"✅ Successfully created post with image! Image URL: {post.featured_image.url}")
        
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    test_image_upload()
