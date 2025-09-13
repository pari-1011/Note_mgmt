from django.db import models
from django.contrib.auth import get_user_model
from notes.models import Subject, validate_file_extension

User = get_user_model()


class PYQ(models.Model):
    """Previous Year Question Paper model"""
    EXAM_TYPE_CHOICES = [
        ('mid_sem', 'Mid Semester'),
        ('end_sem', 'End Semester'),
        ('quiz', 'Quiz'),
        ('assignment', 'Assignment'),
        ('practical', 'Practical'),
    ]
    
    title = models.CharField(max_length=200)
    subject = models.ForeignKey(
        Subject,
        on_delete=models.CASCADE,
        related_name='pyqs'
    )
    exam_year = models.IntegerField(
        help_text='Year when the exam was conducted'
    )
    exam_type = models.CharField(
        max_length=20,
        choices=EXAM_TYPE_CHOICES,
        default='end_sem'
    )
    uploaded_by = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='uploaded_pyqs'
    )
    file = models.FileField(
        upload_to='pyqs/%Y/%m/',
        validators=[validate_file_extension]
    )
    approved = models.BooleanField(
        default=False,
        help_text='Admin approval status'
    )
    download_count = models.IntegerField(default=0)
    description = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.title} ({self.exam_year})"
    
    @property
    def file_size(self):
        """Get file size in bytes"""
        if self.file and hasattr(self.file, 'size'):
            return self.file.size
        return 0
    
    @property
    def file_extension(self):
        """Get file extension"""
        if self.file:
            import os
            return os.path.splitext(self.file.name)[1].lower()
        return ''
    
    class Meta:
        verbose_name = 'PYQ'
        verbose_name_plural = 'PYQs'
        ordering = ['-exam_year', '-created_at']
        unique_together = ['subject', 'exam_year', 'exam_type', 'title']
