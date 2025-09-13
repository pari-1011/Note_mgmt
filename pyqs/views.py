from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import Http404, HttpResponse
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q, F
from datetime import datetime
from .models import PYQ
from .forms import PYQUploadForm, PYQSearchForm, PYQFilterForm
from notes.models import Semester, Subject
import mimetypes
import os


@login_required
def pyq_list(request):
    """List all approved PYQs with filtering and pagination"""
    pyqs = PYQ.objects.filter(approved=True).select_related(
        'subject__semester__department', 'uploaded_by'
    )
    
    # Apply filters
    filter_form = PYQFilterForm(request.GET or None)
    if filter_form.is_valid():
        sort = filter_form.cleaned_data.get('sort', '-exam_year')
        department = filter_form.cleaned_data.get('department')
        exam_type = filter_form.cleaned_data.get('exam_type')
        year_range = filter_form.cleaned_data.get('year_range')
        
        if sort:
            pyqs = pyqs.order_by(sort)
        if department:
            pyqs = pyqs.filter(subject__semester__department=department)
        if exam_type:
            pyqs = pyqs.filter(exam_type=exam_type)
        
        # Year range filtering
        current_year = datetime.now().year
        if year_range == 'current':
            pyqs = pyqs.filter(exam_year=current_year)
        elif year_range == 'recent_3':
            pyqs = pyqs.filter(exam_year__gte=current_year - 2)
        elif year_range == 'recent_5':
            pyqs = pyqs.filter(exam_year__gte=current_year - 4)
    else:
        pyqs = pyqs.order_by('-exam_year', '-created_at')
    
    # Search functionality
    search_query = request.GET.get('q')
    if search_query:
        pyqs = pyqs.filter(
            Q(title__icontains=search_query) |
            Q(description__icontains=search_query) |
            Q(subject__name__icontains=search_query)
        )
    
    # Pagination
    paginator = Paginator(pyqs, 12)  # Show 12 PYQs per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'filter_form': filter_form,
        'search_query': search_query,
        'total_count': pyqs.count()
    }
    return render(request, 'pyqs/list.html', context)


@login_required
def upload_pyq(request):
    """Upload a new PYQ"""
    if request.method == 'POST':
        form = PYQUploadForm(request.POST, request.FILES)
        if form.is_valid():
            pyq = form.save(commit=False)
            pyq.uploaded_by = request.user
            pyq.save()
            
            messages.success(
                request,
                'PYQ uploaded successfully! It will be visible after admin approval.'
            )
            return redirect('pyqs:detail', pk=pyq.pk)
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = PYQUploadForm()
    
    return render(request, 'pyqs/upload.html', {'form': form})


@login_required
def pyq_detail(request, pk):
    """PYQ detail view"""
    pyq = get_object_or_404(PYQ, pk=pk)
    
    # Check if user can view this PYQ
    can_view = (
        pyq.approved or 
        pyq.uploaded_by == request.user or 
        request.user.is_admin_user()
    )
    
    if not can_view:
        messages.error(request, 'PYQ not found or not yet approved.')
        return redirect('pyqs:list')
    
    context = {
        'pyq': pyq,
        'can_edit': pyq.uploaded_by == request.user or request.user.is_admin_user()
    }
    return render(request, 'pyqs/detail.html', context)


@login_required
def download_pyq(request, pk):
    """Download PYQ file and increment download counter"""
    pyq = get_object_or_404(PYQ, pk=pk, approved=True)
    
    if not pyq.file:
        messages.error(request, 'File not found.')
        return redirect('pyqs:detail', pk=pk)
    
    try:
        # Increment download count
        PYQ.objects.filter(pk=pk).update(download_count=F('download_count') + 1)
        
        # Get file path and content type
        file_path = pyq.file.path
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
        return redirect('pyqs:detail', pk=pk)
    except Exception as e:
        messages.error(request, 'Error downloading file.')
        return redirect('pyqs:detail', pk=pk)


@login_required
def search_pyqs(request):
    """Search PYQs with advanced filters"""
    form = PYQSearchForm(request.GET or None)
    pyqs = PYQ.objects.filter(approved=True).select_related(
        'subject__semester__department', 'uploaded_by'
    )
    
    if form.is_valid():
        query = form.cleaned_data.get('q')
        department = form.cleaned_data.get('department')
        semester = form.cleaned_data.get('semester')
        subject = form.cleaned_data.get('subject')
        exam_type = form.cleaned_data.get('exam_type')
        exam_year = form.cleaned_data.get('exam_year')
        
        if query:
            pyqs = pyqs.filter(
                Q(title__icontains=query) |
                Q(description__icontains=query) |
                Q(subject__name__icontains=query)
            )
        
        if department:
            pyqs = pyqs.filter(subject__semester__department=department)
        
        if semester:
            pyqs = pyqs.filter(subject__semester=semester)
        
        if subject:
            pyqs = pyqs.filter(subject=subject)
            
        if exam_type:
            pyqs = pyqs.filter(exam_type=exam_type)
            
        if exam_year:
            pyqs = pyqs.filter(exam_year=exam_year)
    
    pyqs = pyqs.order_by('-exam_year', '-created_at')
    
    # Pagination
    paginator = Paginator(pyqs, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'form': form,
        'page_obj': page_obj,
        'total_results': pyqs.count()
    }
    return render(request, 'pyqs/search.html', context)




