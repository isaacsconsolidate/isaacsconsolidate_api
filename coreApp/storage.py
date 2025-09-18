from cloudinary_storage.storage import MediaCloudinaryStorage

class CloudinaryMediaStorage(MediaCloudinaryStorage):
    def get_available_name(self, name, max_length=None):
        # This will preserve the original filename and path structure
        return name

    def _save(self, name, content):
        # Add your custom folder structure here
        if 'blog/posts/' in name:
            # If it's a blog post image, keep the original path
            pass
        elif 'user/profile/' in name:
            # If it's a user profile image, keep the original path
            pass
        else:
            # Default folder for other uploads
            name = f'isaacs_consolidated/{name}'
            
        return super()._save(name, content)
