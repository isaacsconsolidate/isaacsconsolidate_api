from django.db import models
from django.conf import settings
from django.utils.text import slugify
from django.urls import reverse
from cloudinary.models import CloudinaryField

class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name_plural = 'Categories'
        ordering = ['name']
    
    def __str__(self):
        return self.name
    
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

def get_blog_post_folder(instance, filename):
    """
    Returns the Cloudinary folder path for blog post images.
    Format: isaacs_consolidated/blog/posts/YYYY/MM/DD/slug-timestamp.extension
    """
    from datetime import datetime
    import os
    
    # Get file extension
    ext = os.path.splitext(filename)[1][1:].lower() or 'jpg'
    
    # Create a filename with timestamp to avoid collisions
    timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
    
    # Create a slug from the title for the filename
    slug = slugify(getattr(instance, 'title', 'post'))[:50] or 'post'
    
    # Create folder structure with date
    date_path = datetime.now().strftime('%Y/%m/%d')
    
    # Return the full path
    return f'isaacs_consolidated/blog/posts/{date_path}/{slug}-{timestamp}.{ext}'

class Post(models.Model):
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('published', 'Published'),
        ('archived', 'Archived'),
    ]
    
    title = models.CharField(max_length=200)
    slug = models.SlugField(
        max_length=200, 
        unique=True,
        blank=True,
        null=True,
        help_text='A URL-friendly version of the title. Will be automatically generated.'
    )
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name='blog_posts')
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, related_name='posts')
    excerpt = models.TextField(blank=True)
    content = models.TextField()
    featured_image = CloudinaryField(
        'image',
        folder='isaacs_consolidated/blog/posts',  # Base folder
        use_filename=True,
        unique_filename=True,
        filename_override=None,
        resource_type='image',
        transformation={
            'width': 1200,
            'height': 630,
            'crop': 'fill',
            'quality': 'auto',
            'fetch_format': 'auto'
        },
        format='jpg',
        blank=True,
        null=True
    )
    
    def save(self, *args, **kwargs):
        # Generate slug from title if not provided
        if not self.slug and self.title:
            from django.utils.text import slugify
            base_slug = slugify(self.title)
            slug = base_slug
            counter = 1
            while Post.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1
            self.slug = slug
            
        # If this is a new post or the image is being updated
        if not self.pk or (self.pk and self.featured_image and 'django-saved' not in self.featured_image.tags):
            # Get the current filename
            if self.featured_image:
                # Generate the new path
                from datetime import datetime
                timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
                title_slug = self.slug or 'post'
                date_path = datetime.now().strftime('%Y/%m/%d')
                
                # Get file extension
                import os
                filename = os.path.basename(self.featured_image.name)
                ext = os.path.splitext(filename)[1][1:].lower() or 'jpg'
                
                # Build the new path
                new_path = f'isaacs_consolidated/blog/posts/{date_path}/{slug}-{timestamp}.{ext}'
                
                # Only upload if the path is different
                if not self.featured_image.public_id or not self.featured_image.public_id.startswith(new_path):
                    # Upload the file to the new path
                    from cloudinary import uploader
                    result = uploader.upload(
                        self.featured_image,
                        public_id=new_path,
                        overwrite=True,
                        resource_type='image',
                        folder='',  # Already included in public_id
                        format=ext,
                        transformation=[
                            {'width': 1200, 'height': 630, 'crop': 'fill'},
                            {'quality': 'auto', 'fetch_format': 'auto'}
                        ]
                    )
                    # Update the public_id to the new path
                    self.featured_image.public_id = new_path
        
        super().save(*args, **kwargs)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='draft')
    allow_comments = models.BooleanField(default=True)
    view_count = models.PositiveIntegerField(default=0)
    publish_date = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-publish_date']
        indexes = [
            models.Index(fields=['-publish_date']),
        ]
    
    def __str__(self):
        return self.title
    
    def save(self, *args, **kwargs):
        # Generate slug from title if not provided or if title has changed
        if not self.slug and self.title:  # Only generate slug if title exists
            from django.utils.text import slugify
            from django.db import models
            
            # Create a base slug
            base_slug = slugify(self.title)
            
            # If the slug already exists, add a number to make it unique
            slug = base_slug
            counter = 1
            while Post.objects.filter(slug=slug).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1
            self.slug = slug
                
        super().save(*args, **kwargs)
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Store the original slug to detect changes
        self._old_slug = self.slug if self.pk else None
    
    def get_absolute_url(self):
        return reverse('blog:post_detail', args=[
            self.publish_date.year,
            self.publish_date.month,
            self.publish_date.day,
            self.slug
        ])

class Comment(models.Model):
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='comments')
    name = models.CharField(max_length=100)
    email = models.EmailField()
    content = models.TextField()
    is_approved = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f'Comment by {self.name} on {self.post.title}'
