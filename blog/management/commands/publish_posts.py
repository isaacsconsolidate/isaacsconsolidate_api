from django.core.management.base import BaseCommand
from django.utils import timezone
from blog.models import Post

class Command(BaseCommand):
    help = 'Publish all draft posts or set publish date for published posts without one'

    def handle(self, *args, **options):
        # Publish draft posts
        draft_posts = Post.objects.filter(status='draft')
        for post in draft_posts:
            post.status = 'published'
            if not post.publish_date:
                post.publish_date = timezone.now()
            post.save()
            self.stdout.write(self.style.SUCCESS(f'Published draft: {post.title}'))

        # Set publish date for published posts without one
        published_posts = Post.objects.filter(status='published', publish_date__isnull=True)
        for post in published_posts:
            post.publish_date = timezone.now()
            post.save()
            self.stdout.write(self.style.SUCCESS(f'Set publish date for: {post.title}'))

        self.stdout.write(self.style.SUCCESS('All posts have been processed'))
