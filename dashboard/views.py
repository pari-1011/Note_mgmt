from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import get_user_model
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from notes.models import Note
from pyqs.models import PYQ

User = get_user_model()


@login_required
def dashboard_redirect(request):
    """Redirect to appropriate dashboard based on user role"""
    user = request.user
    if user.is_admin_user():
        return redirect('dashboard:admin_dashboard')
    elif user.is_teacher():
        return redirect('dashboard:teacher_dashboard')
    else:
        return redirect('dashboard:student_dashboard')


@login_required
def student_dashboard(request):
    """Student dashboard view"""
    user = request.user
    
    # Get user's uploads and downloads
    uploaded_notes = Note.objects.filter(uploaded_by=user)
    uploaded_pyqs = PYQ.objects.filter(uploaded_by=user)
    
    # Recent approved notes and PYQs
    recent_notes = Note.objects.filter(approved=True)[:10]
    recent_pyqs = PYQ.objects.filter(approved=True)[:10]
    
    context = {
        'uploaded_notes_count': uploaded_notes.count(),
        'uploaded_pyqs_count': uploaded_pyqs.count(),
        'recent_notes': recent_notes,
        'recent_pyqs': recent_pyqs,
        'total_notes': Note.objects.filter(approved=True).count(),
        'total_pyqs': PYQ.objects.filter(approved=True).count(),
    }
    return render(request, 'dashboard/student.html', context)


@login_required
def teacher_dashboard(request):
    """Teacher dashboard view"""
    user = request.user
    
    # Only approved teachers can access
    if not user.is_teacher():
        return redirect('dashboard:student_dashboard')
    
    # Get teacher's uploads
    uploaded_notes = Note.objects.filter(uploaded_by=user)
    uploaded_pyqs = PYQ.objects.filter(uploaded_by=user)
    
    context = {
        'uploaded_notes': uploaded_notes[:10],
        'uploaded_pyqs': uploaded_pyqs[:10],
        'total_uploaded_notes': uploaded_notes.count(),
        'total_uploaded_pyqs': uploaded_pyqs.count(),
        'approved_notes': uploaded_notes.filter(approved=True).count(),
        'approved_pyqs': uploaded_pyqs.filter(approved=True).count(),
        'pending_notes': uploaded_notes.filter(approved=False).count(),
        'pending_pyqs': uploaded_pyqs.filter(approved=False).count(),
    }
    return render(request, 'dashboard/teacher.html', context)


@login_required
def admin_dashboard(request):
    """Admin dashboard view"""
    user = request.user
    
    # Only admins can access
    if not user.is_admin_user():
        return redirect('dashboard:student_dashboard')
    
    # Get statistics
    total_users = User.objects.count()
    pending_teachers = User.objects.filter(role='teacher', approved=False).count()
    total_notes = Note.objects.count()
    pending_notes = Note.objects.filter(approved=False).count()
    total_pyqs = PYQ.objects.count()
    pending_pyqs = PYQ.objects.filter(approved=False).count()
    
    # Recent uploads for moderation
    recent_notes = Note.objects.filter(approved=False)[:10]
    recent_pyqs = PYQ.objects.filter(approved=False)[:10]
    
    context = {
        'total_users': total_users,
        'pending_teachers': pending_teachers,
        'total_notes': total_notes,
        'pending_notes': pending_notes,
        'total_pyqs': total_pyqs,
        'pending_pyqs': pending_pyqs,
        'recent_notes': recent_notes,
        'recent_pyqs': recent_pyqs,
    }
    return render(request, 'dashboard/admin.html', context)


@login_required
def admin_users(request):
    """Admin user management view"""
    # Only admins can access
    if not request.user.is_admin_user():
        return redirect('dashboard:student_dashboard')
    
    users = User.objects.all()
    
    # Filter by role
    role_filter = request.GET.get('role')
    if role_filter:
        users = users.filter(role=role_filter)
    
    # Filter by approval status
    approved_filter = request.GET.get('approved')
    if approved_filter:
        if approved_filter.lower() == 'true':
            users = users.filter(approved=True)
        elif approved_filter.lower() == 'false':
            users = users.filter(approved=False)
    
    # Search functionality
    search_query = request.GET.get('search')
    if search_query:
        users = users.filter(
            Q(username__icontains=search_query) |
            Q(email__icontains=search_query) |
            Q(first_name__icontains=search_query) |
            Q(last_name__icontains=search_query)
        )
    
    # Order by date joined (newest first)
    users = users.order_by('-date_joined')
    
    # Pagination
    paginator = Paginator(users, 20)  # Show 20 users per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # Count pending teachers
    pending_teachers_count = User.objects.filter(role='teacher', approved=False).count()
    
    context = {
        'users': page_obj,
        'pending_teachers_count': pending_teachers_count,
        'is_paginated': page_obj.has_other_pages(),
        'page_obj': page_obj,
    }
    return render(request, 'dashboard/admin_users.html', context)


@login_required
def approve_teacher(request, user_id):
    """Approve a teacher"""
    if not request.user.is_admin_user():
        return redirect('dashboard:student_dashboard')
    
    if request.method == 'POST':
        user = get_object_or_404(User, pk=user_id, role='teacher')
        user.approved = True
        user.save()
        messages.success(request, f'Teacher {user.get_full_name() or user.username} has been approved.')
    
    return redirect('dashboard:admin_users')


@login_required
def disapprove_teacher(request, user_id):
    """Disapprove a teacher"""
    if not request.user.is_admin_user():
        return redirect('dashboard:student_dashboard')
    
    if request.method == 'POST':
        user = get_object_or_404(User, pk=user_id, role='teacher')
        user.approved = False
        user.save()
        messages.warning(request, f'Teacher {user.get_full_name() or user.username} approval has been revoked.')
    
    return redirect('dashboard:admin_users')


@login_required
def activate_user(request, user_id):
    """Activate a user"""
    if not request.user.is_admin_user():
        return redirect('dashboard:student_dashboard')
    
    if request.method == 'POST':
        user = get_object_or_404(User, pk=user_id)
        user.is_active = True
        user.save()
        messages.success(request, f'User {user.get_full_name() or user.username} has been activated.')
    
    return redirect('dashboard:admin_users')


@login_required
def deactivate_user(request, user_id):
    """Deactivate a user"""
    if not request.user.is_admin_user():
        return redirect('dashboard:student_dashboard')
    
    if request.method == 'POST':
        user = get_object_or_404(User, pk=user_id)
        if user == request.user:
            messages.error(request, 'You cannot deactivate yourself.')
        else:
            user.is_active = False
            user.save()
            messages.success(request, f'User {user.get_full_name() or user.username} has been deactivated.')
    
    return redirect('dashboard:admin_users')
