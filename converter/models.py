from django.db import models

class MediaFile(models.Model):
    items = [
        ('video', 'Video'),
        ('audio', 'Audio'),
    ]
    file = models.FileField(upload_to='uploads/')
    file_type = models.CharField(max_length=10, choices=items, default='video')
    processed_file = models.FileField(upload_to='processed/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.file.name} ({self.file_type})"
