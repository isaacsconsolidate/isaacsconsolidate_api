# Blog API Documentation

This document outlines the available endpoints for the blog functionality.

## Base URL
All endpoints are prefixed with `/api/blog/`.

## Authentication
- Endpoints that require authentication are marked with 🔒
- Admin-only endpoints are marked with 👑

## Blog Posts

### List All Published Posts
```
GET /api/blog/posts/
```

**Query Parameters:**
- `category` (optional): Filter by category slug
- `search` (optional): Search in title, content, or excerpt

### Get Single Post
```
GET /api/blog/posts/{year}/{month}/{day}/{slug}/
```

### Create New Post 👑
```
POST /api/blog/posts/create/
```

**Required Fields:**
- `title`: String
- `content`: String
- `category`: ID of the category
- `status`: 'draft' or 'published'
- `publish_date`: ISO 8601 format (e.g., 2025-09-11T12:00:00Z)
- `featured_image`: Image file (optional)

### Update Post 👑
```
PUT /api/blog/posts/{id}/
PATCH /api/blog/posts/{id}/
```

### Delete Post 👑
```
DELETE /api/blog/posts/{id}/delete/
```

## Categories

### List All Categories
```
GET /api/blog/categories/
```

### Create New Category 👑
```
POST /api/blog/categories/create/
```

**Required Fields:**
- `name`: String
- `description`: String (optional)

## Comments

### List Comments for a Post
```
GET /api/blog/posts/{post_id}/comments/
```

### Create New Comment 🔒
```
POST /api/blog/posts/{post_id}/comments/create/
```

**Required Fields:**
- `content`: String

### Moderate Comment 👑
```
PATCH /api/blog/comments/{id}/moderate/
```

**Request Body:**
```json
{
    "is_approved": true
}
```

## Image Uploads

Featured images are automatically uploaded to Cloudinary with the following transformations:
- Resized to 1200x630px
- Auto-cropped to fill dimensions
- Optimized for web

Images are stored in the format:
`isaacs_consolidated/blog/posts/YYYY/MM/DD/slug-timestamp.extension`

## Permissions

- **Public**: Anyone can view posts, categories, and approved comments
- **Authenticated Users**: Can create comments
- **Admin Users**: Can create, update, and delete posts and categories, and moderate comments

## Environment Variables
Make sure these are set in your `.env` file:

```
CLOUDINARY_CLOUD_NAME=your_cloud_name
CLOUDINARY_API_KEY=your_api_key
CLOUDINARY_API_SECRET=your_api_secret
```
