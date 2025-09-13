from django.contrib import admin
from .models import PYQ


@admin.register(PYQ)
class PYQAdmin(admin.ModelAdmin):
    list_display = ('title', 'subject', 'exam_year', 'exam_type', 'uploaded_by', 'approved', 'download_count', 'created_at')
    list_filter = ('approved', 'exam_type', 'exam_year', 'subject__semester__department', 'subject', 'created_at')
    search_fields = ('title', 'description', 'uploaded_by__username')
    ordering = ('-exam_year', '-created_at')
    actions = ['approve_pyqs', 'disapprove_pyqs']
    
    def approve_pyqs(self, request, queryset):
        updated = queryset.update(approved=True)
        self.message_user(request, f"{updated} PYQs approved.")
    approve_pyqs.short_description = "Approve selected PYQs"
    
    def disapprove_pyqs(self, request, queryset):
        updated = queryset.update(approved=False)
        self.message_user(request, f"{updated} PYQs disapproved.")
    disapprove_pyqs.short_description = "Disapprove selected PYQs"
