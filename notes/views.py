from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import Http404, HttpResponse, JsonResponse
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q, F
from django.views.decorators.http import require_POST
from .models import Note, NoteLike, NoteComment, Semester, Subject
from .forms import NoteUploadForm, NoteSearchForm, NoteCommentForm, NoteFilterForm
import mimetypes
import os


@login_required
def notes_list(request):
    """List all approved notes with filtering and pagination"""
    notes = Note.objects.filter(approved=True).select_related(
        'subject__semester__department', 'uploaded_by'
    )
    
    # Apply filters
    filter_form = NoteFilterForm(request.GET or None)
    if filter_form.is_valid():
        sort = filter_form.cleaned_data.get('sort', '-created_at')
        department = filter_form.cleaned_data.get('department')
        
        if sort:
            notes = notes.order_by(sort)
        if department:
            notes = notes.filter(subject__semester__department=department)
    else:
        notes = notes.order_by('-created_at')
    
    # Search functionality
    search_query = request.GET.get('q')
    if search_query:
        notes = notes.filter(
            Q(title__icontains=search_query) |
            Q(description__icontains=search_query) |
            Q(subject__name__icontains=search_query)
        )
    
    # Pagination
    paginator = Paginator(notes, 12)  # Show 12 notes per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'filter_form': filter_form,
        'search_query': search_query,
        'total_count': notes.count()
    }
    return render(request, 'notes/list.html', context)


@login_required
def upload_note(request):
    """Upload a new note"""
    if request.method == 'POST':
        form = NoteUploadForm(request.POST, request.FILES)
        if form.is_valid():
            note = form.save(commit=False)
            note.uploaded_by = request.user
            note.save()
            
            messages.success(
                request,
                'Note uploaded successfully! It will be visible after admin approval.'
            )
            return redirect('notes:detail', pk=note.pk)
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = NoteUploadForm()
    
    return render(request, 'notes/upload.html', {'form': form})


@login_required
def note_detail(request, pk):
    """Note detail view with comments and like functionality"""
    note = get_object_or_404(Note, pk=pk)
    
    # Check if user can view this note
    can_view = (
        note.approved or 
        note.uploaded_by == request.user or 
        request.user.is_admin_user()
    )
    
    if not can_view:
        messages.error(request, 'Note not found or not yet approved.')
        return redirect('notes:list')
    
    # Check if user has liked this note
    user_liked = False
    if request.user.is_authenticated:
        user_liked = NoteLike.objects.filter(
            note=note, user=request.user
        ).exists()
    
    # Get comments
    comments = note.comments.select_related('user').order_by('-created_at')
    
    # Comment form
    comment_form = NoteCommentForm()
    
    context = {
        'note': note,
        'user_liked': user_liked,
        'comments': comments,
        'comment_form': comment_form,
        'can_edit': note.uploaded_by == request.user or request.user.is_admin_user()
    }
    return render(request, 'notes/detail.html', context)


@login_required
def download_note(request, pk):
    """Download note file and increment download counter"""
    note = get_object_or_404(Note, pk=pk, approved=True)
    
    if not note.file:
        messages.error(request, 'File not found.')
        return redirect('notes:detail', pk=pk)
    
    try:
        # Increment download count
        Note.objects.filter(pk=pk).update(download_count=F('download_count') + 1)
        
        # Get file path and content type
        file_path = note.file.path
        content_type, _ = mimetypes.guess_type(file_path)
        
        if not content_type:
            content_type = 'application/octet-stream'
        
        # Serve file
        with open(file_path, 'rb') as file:
            response = HttpResponse(file.read(), content_type=content_type)
            response['Content-Disposition'] = f'attachment; filename="{os.path.basename(file_path)}"'
            return response
            
    except FileNotFoundError:
        messages.error(request, 'File not found on server.')
        return redirect('notes:detail', pk=pk)
    except Exception as e:
        messages.error(request, 'Error downloading file.')
        return redirect('notes:detail', pk=pk)


@login_required
@require_POST
def toggle_like(request, pk):
    """Toggle like on note"""
    note = get_object_or_404(Note, pk=pk, approved=True)
    
    like, created = NoteLike.objects.get_or_create(
        note=note,
        user=request.user
    )
    
    if not created:
        # Unlike
        like.delete()
        note.likes_count = max(0, note.likes_count - 1)
        liked = False
    else:
        # Like
        note.likes_count += 1
        liked = True
    
    note.save()
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({
            'liked': liked,
            'likes_count': note.likes_count
        })
    
    return redirect('notes:detail', pk=pk)


@login_required
@require_POST
def add_comment(request, pk):
    """Add comment to note"""
    note = get_object_or_404(Note, pk=pk, approved=True)
    form = NoteCommentForm(request.POST)
    
    if form.is_valid():
        comment = form.save(commit=False)
        comment.note = note
        comment.user = request.user
        comment.save()
        
        messages.success(request, 'Comment added successfully!')
    else:
        messages.error(request, 'Please provide a valid comment.')
    
    return redirect('notes:detail', pk=pk)


@login_required
def search_notes(request):
    """Search notes with advanced filters"""
    form = NoteSearchForm(request.GET or None)
    notes = Note.objects.filter(approved=True).select_related(
        'subject__semester__department', 'uploaded_by'
    )
    
    if form.is_valid():
        query = form.cleaned_data.get('q')
        department = form.cleaned_data.get('department')
        semester = form.cleaned_data.get('semester')
        subject = form.cleaned_data.get('subject')
        
        if query:
            notes = notes.filter(
                Q(title__icontains=query) |
                Q(description__icontains=query) |
                Q(subject__name__icontains=query)
            )
        
        if department:
            notes = notes.filter(subject__semester__department=department)
        
        if semester:
            notes = notes.filter(subject__semester=semester)
        
        if subject:
            notes = notes.filter(subject=subject)
    
    notes = notes.order_by('-created_at')
    
    # Pagination
    paginator = Paginator(notes, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'form': form,
        'page_obj': page_obj,
        'total_results': notes.count()
    }
    return render(request, 'notes/search.html', context)




