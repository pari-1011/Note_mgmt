from django.db import models
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
import os

User = get_user_model()


def validate_file_extension(value):
    """Validate uploaded file extensions"""
    from django.conf import settings
    ext = os.path.splitext(value.name)[1].lower()
    if ext not in settings.ALLOWED_FILE_EXTENSIONS:
        raise ValidationError(f'Unsupported file extension: {ext}')


class Department(models.Model):
    """Department model for organizing notes"""
    name = models.CharField(
        max_length=100,
        unique=True,
        help_text='Department name (e.g., Computer Science, Mechanical)'
    )
    code = models.CharField(
        max_length=10,
        unique=True,
        help_text='Department code (e.g., CS, ME)'
    )
    description = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.name
    
    class Meta:
        ordering = ['name']


class Semester(models.Model):
    """Semester model for organizing content by semester"""
    department = models.ForeignKey(
        Department,
        on_delete=models.CASCADE,
        related_name='semesters'
    )
    number = models.IntegerField(
        help_text='Semester number (1-8)'
    )
    name = models.CharField(
        max_length=50,
        help_text='Semester name (e.g., First Semester, Second Semester)'
    )
    
    def __str__(self):
        return f"{self.department.name} - Semester {self.number}"
    
    class Meta:
        unique_together = ['department', 'number']
        ordering = ['department', 'number']


class Subject(models.Model):
    """Subject model for organizing notes by subject"""
    semester = models.ForeignKey(
        Semester,
        on_delete=models.CASCADE,
        related_name='subjects'
    )
    name = models.CharField(max_length=100)
    code = models.CharField(
        max_length=20,
        help_text='Subject code (e.g., CS101, ME201)'
    )
    credits = models.IntegerField(default=3)
    description = models.TextField(blank=True, null=True)
    
    def __str__(self):
        return f"{self.code} - {self.name}"
    
    @property
    def department(self):
        return self.semester.department
    
    class Meta:
        unique_together = ['semester', 'code']
        ordering = ['code']


class Note(models.Model):
    """Note model for storing uploaded notes"""
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True, null=True)
    subject = models.ForeignKey(
        Subject,
        on_delete=models.CASCADE,
        related_name='notes'
    )
    uploaded_by = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='uploaded_notes'
    )
    file = models.FileField(
        upload_to='notes/%Y/%m/',
        validators=[validate_file_extension]
    )
    approved = models.BooleanField(
        default=False,
        help_text='Admin approval status'
    )
    download_count = models.IntegerField(default=0)
    likes_count = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return self.title
    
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
            return os.path.splitext(self.file.name)[1].lower()
        return ''
    
    class Meta:
        ordering = ['-created_at']


class NoteLike(models.Model):
    """Model to track note likes"""
    note = models.ForeignKey(
        Note,
        on_delete=models.CASCADE,
        related_name='likes'
    )
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['note', 'user']


class NoteComment(models.Model):
    """Model for note comments"""
    note = models.ForeignKey(
        Note,
        on_delete=models.CASCADE,
        related_name='comments'
    )
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )
    comment = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Comment by {self.user.username} on {self.note.title}"
    
    class Meta:
        ordering = ['-created_at']
