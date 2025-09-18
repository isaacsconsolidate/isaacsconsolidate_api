from django.contrib import admin
from django import forms
from django.utils import timezone
from .models import Category, Post, Comment

class PostAdminForm(forms.ModelForm):
    publish_date = forms.DateField(widget=forms.DateInput(attrs={'type': 'date', 'class': 'vDateField'}), required=False)
    publish_time = forms.TimeField(widget=forms.TimeInput(attrs={'type': 'time', 'class': 'vTimeField'}), required=False)
    
    class Meta:
        model = Post
        fields = '__all__'
        
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.publish_date:
            self.initial['publish_date'] = self.instance.publish_date.date()
            self.initial['publish_time'] = self.instance.publish_date.time()
            
    def save(self, commit=True):
        instance = super().save(commit=False)
        publish_date = self.cleaned_data.get('publish_date')
        publish_time = self.cleaned_data.get('publish_time')
        
        if publish_date and publish_time:
            from django.utils import timezone
            import datetime
            instance.publish_date = timezone.make_aware(
                datetime.datetime.combine(publish_date, publish_time)
            )
        elif publish_date:
            # If only date is provided, set time to 00:00
            instance.publish_date = timezone.make_aware(
                datetime.datetime.combine(publish_date, datetime.time(0, 0))
            )
            
        if commit:
            instance.save()
            self.save_m2m()
        return instance
        
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.publish_date:
            self.initial['publish_date'] = self.instance.publish_date.strftime('%Y-%m-%dT%H:%M')

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'created_at')
    search_fields = ('name', 'description')
    prepopulated_fields = {'slug': ('name',)}
    readonly_fields = ('created_at', 'updated_at')

@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    form = PostAdminForm
    list_display = ('title', 'category', 'author', 'status', 'publish_date', 'view_count')
    list_filter = ('status', 'category', 'publish_date')
    search_fields = ('title', 'content', 'excerpt')
    date_hierarchy = 'publish_date'
    ordering = ('-publish_date',)
    readonly_fields = ('view_count', 'created_at', 'updated_at')
    
    fieldsets = (
        (None, {
            'fields': [
                'title',
                ('slug', 'status'),
                ('category', 'author'),
            ],
            'classes': ('wide', 'extrapretty'),
        }),
        ('Content', {
            'fields': [
                'excerpt',
                'content',
            ],
            'classes': ('wide', 'extrapretty'),
            'description': 'Main content of your blog post',
        }),
        ('Publishing', {
            'fields': [
                'featured_image',
                ('publish_date', 'publish_time'),
            ],
            'classes': ('wide', 'extrapretty'),
            'description': 'Set when this post should be published',
        }),
        ('Statistics', {
            'fields': [
                'view_count',
                ('created_at', 'updated_at'),
            ],
            'classes': ('collapse', 'extrapretty'),
            'description': 'Automatically updated statistics',
        }),
    )
    
    class Media:
        css = {
            'all': (
                'admin/css/forms.css',
                'admin/css/widgets.css',
                'admin/css/custom_admin.css',
            )
        }
        js = (
            'admin/js/calendar.js',
            'admin/js/admin/DateTimeShortcuts.js',
        )
    
    def save_model(self, request, obj, form, change):
        if not obj.author_id:
            obj.author = request.user
        super().save_model(request, obj, form, change)

@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'post', 'created_at', 'is_approved')
    list_filter = ('is_approved', 'created_at')
    search_fields = ('name', 'email', 'content')
    readonly_fields = ('created_at', 'updated_at')

# Only register models that exist in models.py
