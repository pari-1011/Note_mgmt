from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser


class CustomUserAdmin(UserAdmin):
    """Custom user admin with role management"""
    list_display = ('username', 'email', 'first_name', 'last_name', 'role', 'approved', 'is_active', 'date_joined')
    list_filter = ('role', 'approved', 'is_active', 'date_joined')
    search_fields = ('username', 'email', 'first_name', 'last_name')
    ordering = ('-date_joined',)
    
    fieldsets = UserAdmin.fieldsets + (
        ('Additional Info', {
            'fields': ('role', 'approved', 'phone_number')
        }),
    )
    
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Additional Info', {
            'fields': ('email', 'first_name', 'last_name', 'role', 'approved', 'phone_number')
        }),
    )
    
    actions = ['approve_teachers', 'disapprove_teachers']
    
    def approve_teachers(self, request, queryset):
        """Approve selected teacher accounts"""
        updated = queryset.filter(role='teacher').update(approved=True)
        self.message_user(request, f"{updated} teacher accounts approved.")
    approve_teachers.short_description = "Approve selected teachers"
    
    def disapprove_teachers(self, request, queryset):
        """Disapprove selected teacher accounts"""
        updated = queryset.filter(role='teacher').update(approved=False)
        self.message_user(request, f"{updated} teacher accounts disapproved.")
    disapprove_teachers.short_description = "Disapprove selected teachers"


admin.site.register(CustomUser, CustomUserAdmin)
