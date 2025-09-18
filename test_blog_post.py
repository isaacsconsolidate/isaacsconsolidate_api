import os
import django

def test_blog_post_creation():
    # Set up Django environment
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'isaacsconsolidated_api.settings')
    django.setup()
    
    from django.contrib.auth import get_user_model
    from blog.models import Category, Post
    from datetime import datetime, timedelta
    
    try:
        # Get or create a test user
        User = get_user_model()
        user, created = User.objects.get_or_create(
            email='test@example.com',
            defaults={
                'first_name': 'Test',
                'last_name': 'User',
                'is_active': True,
                'is_staff': True
            }
        )
        if created:
            user.set_password('testpass123')
            user.save()
        
        # Get or create a test category
        category, _ = Category.objects.get_or_create(
            name='Test Category',
            defaults={
                'description': 'A test category'
            }
        )
        
        # Create a test blog post with timezone-aware datetimes
        from django.utils import timezone
        now = timezone.now()
        
        post = Post(
            title='Test Blog Post',
            slug='test-blog-post',
            author=user,
            category=category,
            content='This is a test blog post content.',
            status='draft',
            publish_date=now + timedelta(days=1),
            created_at=now,
            updated_at=now
        )
        
        # Try to save without image first
        post.save()
        print("✅ Successfully created blog post without image!")
        
        # Now try with an image (if you want to test image upload, uncomment below)
        # from django.core.files.uploadedfile import SimpleUploadedFile
        # from io import BytesIO
        # from PIL import Image
        # 
        # # Create a test image
        # image = Image.new('RGB', (100, 100), color='red')
        # image_io = BytesIO()
        # image.save(image_io, format='JPEG')
        # 
        # # Create a test file
        # test_image = SimpleUploadedFile(
        #     'test.jpg',
        #     image_io.getvalue(),
        #     content_type='image/jpeg'
        # )
        # 
        # # Try to save with image
        # post.featured_image = test_image
        # post.save()
        # print("✅ Successfully updated blog post with image!")
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    test_blog_post_creation()
