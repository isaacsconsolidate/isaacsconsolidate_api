from django.urls import path
from . import views

app_name = 'blog_api'

urlpatterns = [
    # Blog post endpoints
    path('posts/', views.post_list, name='post-list'),
    path('posts/create/', views.create_post, name='post-create'),
    path('posts/<int:pk>/', views.update_post, name='post-update'),
    path('posts/<int:pk>/delete/', views.delete_post, name='post-delete'),
    path('posts/<slug:slug>/', views.post_detail, name='post-detail'),
    
    # Category endpoints
    path('categories/', views.category_list, name='category-list'),
    path('categories/create/', views.create_category, name='category-create'),
    
    # Comment endpoints
    path('posts/<int:post_pk>/comments/', views.post_comments, name='post-comments'),
    path('posts/<int:post_pk>/comments/create/', views.create_comment, name='comment-create'),
    path('comments/<int:pk>/moderate/', views.moderate_comment, name='comment-moderate'),
]