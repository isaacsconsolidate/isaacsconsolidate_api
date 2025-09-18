from django.shortcuts import get_object_or_404
from django.db.models import Count, Q
from rest_framework.decorators import api_view, permission_classes, parser_classes
from rest_framework.permissions import AllowAny, IsAuthenticated, IsAdminUser
from rest_framework.response import Response
from rest_framework import status
from rest_framework.parsers import MultiPartParser, FormParser
from .models import Post, Category, Comment
from .serializers import (
    PostListSerializer, PostDetailSerializer, 
    CategorySerializer, CommentSerializer
)
from django.utils import timezone
from django.contrib.auth import get_user_model
import logging
import os

# Set up logging
log_file = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'debug.log')
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(log_file),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

User = get_user_model()

# Blog Post Views
@api_view(['GET'])
@permission_classes([AllowAny])
def post_list(request):
    """
    List all published blog posts with optional filtering by category, tag, or search query.
    """
    queryset = Post.objects.filter(
        status='published'
    ).filter(
        Q(publish_date__lte=timezone.now()) | Q(publish_date__isnull=True)
    ).select_related('author', 'category')
    
    # Filter by category
    category_slug = request.query_params.get('category')
    if category_slug:
        queryset = queryset.filter(category__slug=category_slug)
    
    # Search functionality
    search_query = request.query_params.get('search', '')
    if search_query:
        queryset = queryset.filter(
            Q(title__icontains=search_query) |
            Q(content__icontains=search_query) |
            Q(excerpt__icontains=search_query)
        )
    
    serializer = PostListSerializer(queryset, many=True, context={'request': request})
    return Response(serializer.data)

@api_view(['GET'])
@permission_classes([AllowAny])
def post_detail(request, slug):
    """
    Retrieve a single blog post by its slug.
    """
    post = get_object_or_404(
        Post,
        slug=slug,
        status='published'
    )
    
    # Increment view count
    post.view_count += 1
    post.save(update_fields=['view_count'])
    
    serializer = PostDetailSerializer(post, context={'request': request})
    return Response(serializer.data)

@api_view(['POST'])
@permission_classes([IsAdminUser])
@parser_classes([MultiPartParser, FormParser])
def create_post(request):
    """
    Create a new blog post (admin only).
    """
    logger.info("=== Starting create_post view ===")
    logger.info(f"Request method: {request.method}")
    logger.info(f"Content type: {request.content_type}")
    logger.info(f"Request headers: {dict(request.headers)}")
    
    # Create a mutable copy of the request data
    data = {}
    for key, value in request.data.items():
        if hasattr(value, 'file'):
            data[key] = value
        else:
            if isinstance(value, list) and len(value) == 1:
                data[key] = value[0]
            else:
                data[key] = value
    
    # Remove slug from the data if it exists (we'll generate it automatically)
    data.pop('slug', None)
    
    # Handle the category
    if 'category' in data and data['category']:
        try:
            category = Category.objects.get(id=data['category'])
            data['category'] = category.id
        except (ValueError, Category.DoesNotExist):
            return Response(
                {'error': 'Invalid category ID'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
    
    # Set default status if not provided
    if 'status' not in data or not data['status']:
        data['status'] = 'draft'
    
    # Set publish_date if status is published and no date is provided
    if data['status'] == 'published' and 'publish_date' not in data:
        from django.utils import timezone
        data['publish_date'] = timezone.now()
    
    # Serialize and validate the data
    serializer = PostDetailSerializer(
        data=data,
        context={'request': request}
    )
    
    if serializer.is_valid():
        try:
            # Set the author to the current user and save
            post = serializer.save(author=request.user)
            return Response(
                PostDetailSerializer(post, context={'request': request}).data,
                status=status.HTTP_201_CREATED
            )
        except Exception as e:
            return Response(
                {"detail": str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )
    
    # Log the validation errors for debugging
    print("Validation errors:", serializer.errors)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['PUT', 'PATCH'])
@permission_classes([IsAdminUser])
@parser_classes([MultiPartParser, FormParser])
def update_post(request, pk):
    """
    Update an existing blog post (admin only).
    """
    post = get_object_or_404(Post, pk=pk)
    serializer = PostDetailSerializer(
        post, 
        data=request.data, 
        partial=request.method == 'PATCH',
        context={'request': request}
    )
    
    if serializer.is_valid():
        post = serializer.save()
        return Response(PostDetailSerializer(post, context={'request': request}).data)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['DELETE'])
@permission_classes([IsAdminUser])
def delete_post(request, pk):
    """
    Delete a blog post (admin only).
    """
    post = get_object_or_404(Post, pk=pk)
    post.delete()
    return Response(status=status.HTTP_204_NO_CONTENT)

# Category Views
@api_view(['GET'])
@permission_classes([AllowAny])
def category_list(request):
    """
    List all categories with post counts.
    """
    categories = Category.objects.annotate(
        post_count=Count('posts', filter=Q(posts__status='published'))
    )
    serializer = CategorySerializer(categories, many=True)
    return Response(serializer.data)

@api_view(['POST'])
@permission_classes([IsAdminUser])
def create_category(request):
    """
    Create a new category (admin only).
    """
    serializer = CategorySerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

# Comment Views
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_comment(request, post_pk):
    """
    Create a new comment on a blog post.
    """
    post = get_object_or_404(Post, pk=post_pk, status='published')
    
    if not post.allow_comments:
        return Response(
            {"detail": "Comments are disabled for this post."},
            status=status.HTTP_403_FORBIDDEN
        )
    
    data = request.data.copy()
    data['post'] = post.pk
    data['name'] = request.user.get_full_name() or request.user.username
    data['email'] = request.user.email
    
    serializer = CommentSerializer(data=data)
    if serializer.is_valid():
        comment = serializer.save()
        return Response(
            CommentSerializer(comment).data,
            status=status.HTTP_201_CREATED
        )
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET'])
@permission_classes([AllowAny])
def post_comments(request, post_pk):
    """
    List all approved comments for a specific blog post.
    """
    post = get_object_or_404(Post, pk=post_pk, status='published')
    comments = post.comments.filter(is_approved=True).order_by('created_at')
    serializer = CommentSerializer(comments, many=True)
    return Response(serializer.data)

@api_view(['PUT', 'PATCH'])
@permission_classes([IsAdminUser])
def moderate_comment(request, pk):
    """
    Approve or delete a comment (admin only).
    """
    comment = get_object_or_404(Comment, pk=pk)
    
    if 'is_approved' in request.data:
        comment.is_approved = request.data['is_approved']
        comment.save()
        return Response(CommentSerializer(comment).data)
    
    return Response(
        {"detail": "No valid action provided."},
        status=status.HTTP_400_BAD_REQUEST
    )