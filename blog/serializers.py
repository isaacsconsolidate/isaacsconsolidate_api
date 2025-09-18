from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import Category, Post, Comment
import cloudinary.uploader

User = get_user_model()

# Custom Cloudinary Image Field
class CloudinaryImageField(serializers.Field):
    def to_representation(self, value):
        if not value:
            return None
        # Return just the public_id without the image/upload/ prefix
        return str(value)

# Simple user serializer for blog posts
class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'first_name', 'last_name']
        read_only_fields = ['id']
        
class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'name', 'slug']
        read_only_fields = ['id', 'slug']

class PostListSerializer(serializers.ModelSerializer):
    category = CategorySerializer(read_only=True)
    category_id = serializers.PrimaryKeyRelatedField(
        queryset=Category.objects.all(),
        source='category',
        write_only=True,
        required=False
    )
    author = UserSerializer(read_only=True)
    featured_image_url = serializers.SerializerMethodField()
    
    def get_featured_image_url(self, obj):
        if not obj.featured_image:
            return None
        # Return the full Cloudinary URL
        return f"https://res.cloudinary.com/ddmaavlrd/image/upload/{obj.featured_image}"
    
    class Meta:
        model = Post
        fields = [
            'id', 'title', 'slug', 'excerpt', 'featured_image', 'featured_image_url',
            'publish_date', 'category', 'category_id', 'author', 'status'
        ]
        read_only_fields = ['id', 'publish_date', 'slug']

class PostDetailSerializer(serializers.ModelSerializer):
    category = CategorySerializer(read_only=True)
    category_id = serializers.PrimaryKeyRelatedField(
        queryset=Category.objects.all(),
        source='category',
        write_only=True,
        required=False
    )
    author = UserSerializer(read_only=True)
    featured_image_url = serializers.SerializerMethodField()
    
    def get_featured_image_url(self, obj):
        if not obj.featured_image:
            return None
        # Return the full Cloudinary URL
        return f"https://res.cloudinary.com/ddmaavlrd/image/upload/{obj.featured_image}"
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Make slug field completely optional
        self.fields['slug'] = serializers.SlugField(
            required=False,
            allow_blank=True,
            allow_null=True,
            read_only=True
        )
    
    class Meta:
        model = Post
        fields = [
            'id', 'title', 'slug', 'content', 'excerpt', 'featured_image', 'featured_image_url',
            'publish_date', 'category', 'category_id', 'author', 'view_count', 
            'status', 'allow_comments'
        ]
        read_only_fields = ['id', 'view_count', 'slug']
    
    def create(self, validated_data):
        # Set the author to the current user
        validated_data['author'] = self.context['request'].user
        
        # Ensure we have a valid status
        validated_data.setdefault('status', 'draft')
        
        # Set publish_date if status is published and no date is provided
        if validated_data['status'] == 'published' and 'publish_date' not in validated_data:
            from django.utils import timezone
            validated_data['publish_date'] = timezone.now()
        
        # Create and save the instance
        return Post.objects.create(**validated_data)
    
    def update(self, instance, validated_data):
        # Prevent slug from being updated through the API
        validated_data.pop('slug', None)
        
        # Update the instance with validated data
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        return instance

class CommentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Comment
        fields = ['id', 'name', 'email', 'content', 'is_approved', 'created_at']
        read_only_fields = ['id', 'is_approved', 'created_at']

    