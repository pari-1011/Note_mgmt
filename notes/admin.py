from django.contrib import admin
from .models import Department, Semester, Subject, Note, NoteLike, NoteComment


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ('name', 'code', 'created_at')
    search_fields = ('name', 'code')
    ordering = ('name',)


@admin.register(Semester)
class SemesterAdmin(admin.ModelAdmin):
    list_display = ('department', 'number', 'name')
    list_filter = ('department', 'number')
    search_fields = ('name', 'department__name')
    ordering = ('department', 'number')


@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ('code', 'name', 'semester', 'credits')
    list_filter = ('semester__department', 'semester', 'credits')
    search_fields = ('code', 'name', 'semester__name')
    ordering = ('semester__department', 'semester__number', 'code')


@admin.register(Note)
class NoteAdmin(admin.ModelAdmin):
    list_display = ('title', 'subject', 'uploaded_by', 'approved', 'download_count', 'likes_count', 'created_at')
    list_filter = ('approved', 'subject__semester__department', 'subject', 'created_at')
    search_fields = ('title', 'description', 'uploaded_by__username')
    ordering = ('-created_at',)
    actions = ['approve_notes', 'disapprove_notes']
    
    def approve_notes(self, request, queryset):
        updated = queryset.update(approved=True)
        self.message_user(request, f"{updated} notes approved.")
    approve_notes.short_description = "Approve selected notes"
    
    def disapprove_notes(self, request, queryset):
        updated = queryset.update(approved=False)
        self.message_user(request, f"{updated} notes disapproved.")
    disapprove_notes.short_description = "Disapprove selected notes"


@admin.register(NoteLike)
class NoteLikeAdmin(admin.ModelAdmin):
    list_display = ('note', 'user', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('note__title', 'user__username')
    ordering = ('-created_at',)


@admin.register(NoteComment)
class NoteCommentAdmin(admin.ModelAdmin):
    list_display = ('note', 'user', 'comment', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('note__title', 'user__username', 'comment')
    ordering = ('-created_at',)
