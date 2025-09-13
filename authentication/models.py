from django.db import models
from django.contrib.auth.models import AbstractUser


class CustomUser(AbstractUser):
    ROLE_CHOICES = [
        ('student', 'Student'),
        ('teacher', 'Teacher'),
        ('admin', 'Admin'),
    ]
    
    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default='student'
    )
    
    approved = models.BooleanField(
        default=False,
        help_text='Admin approval required for teachers'
    )
    
    phone_number = models.CharField(
        max_length=15,
        blank=True,
        null=True
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"
    
    def is_teacher(self):
        return self.role == 'teacher' and self.approved
    
    def is_student(self):
        return self.role == 'student'
    
    def is_admin_user(self):
        return self.role == 'admin'
    
    def save(self, *args, **kwargs):
        # Auto-approve students and admins
        if self.role in ['student', 'admin']:
            self.approved = True
        super().save(*args, **kwargs)
    
    class Meta:
        db_table = 'auth_user'
