from django import forms
from django.core.exceptions import ValidationError
from .models import PYQ
from notes.models import Department, Semester, Subject
import os
from datetime import datetime


class PYQUploadForm(forms.ModelForm):
    """Form for uploading PYQs"""
    
    department = forms.ModelChoiceField(
        queryset=Department.objects.all(),
        widget=forms.Select(attrs={
            'class': 'form-control',
            'id': 'id_department'
        }),
        empty_label="Select Department"
    )
    
    semester_name = forms.CharField(
        max_length=50,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'id': 'id_semester_name',
            'placeholder': 'Enter semester (e.g., 1st Semester, 2nd Semester, Fall 2024)'
        }),
        help_text='Enter the semester name manually'
    )
    
    subject_name = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'id': 'id_subject_name',
            'placeholder': 'Enter subject name (e.g., Operating Systems, Physics I)'
        }),
        help_text='Enter the subject name manually'
    )
    
    class Meta:
        model = PYQ
        fields = ['title', 'exam_year', 'exam_type', 'description', 'file']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter PYQ title (e.g., CS101 End Semester 2024)',
                'maxlength': 200
            }),
            'exam_year': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 2000,
                'max': datetime.now().year + 1,
                'placeholder': f'Enter exam year (e.g., {datetime.now().year})'
            }),
            'exam_type': forms.Select(attrs={
                'class': 'form-control'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Additional details about the question paper (optional)'
            }),
            'file': forms.ClearableFileInput(attrs={
                'class': 'form-control',
                'accept': '.pdf,.doc,.docx,.jpg,.jpeg,.png'
            })
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Set current year as default
        current_year = datetime.now().year
        self.fields['exam_year'].initial = current_year
        
        # If editing an existing PYQ, populate the text fields
        if self.instance.pk and hasattr(self.instance, 'subject'):
            self.fields['department'].initial = self.instance.subject.semester.department
            self.fields['semester_name'].initial = self.instance.subject.semester.name
            self.fields['subject_name'].initial = self.instance.subject.name
    
    def clean_exam_year(self):
        exam_year = self.cleaned_data.get('exam_year')
        current_year = datetime.now().year
        
        if exam_year and (exam_year < 2000 or exam_year > current_year + 1):
            raise ValidationError(f'Exam year must be between 2000 and {current_year + 1}.')
        
        return exam_year
    
    def clean_file(self):
        file = self.cleaned_data.get('file')
        if file:
            # Check file size (50MB limit)
            if file.size > 50 * 1024 * 1024:
                raise ValidationError('File size cannot exceed 50MB.')
            
            # Check file extension - PYQs are typically PDF or image files
            from django.conf import settings
            ext = os.path.splitext(file.name)[1].lower()
            allowed_pyq_extensions = ['.pdf', '.doc', '.docx', '.jpg', '.jpeg', '.png']
            
            if ext not in allowed_pyq_extensions:
                allowed_exts = ', '.join(allowed_pyq_extensions)
                raise ValidationError(f'File type not allowed for PYQs. Allowed types: {allowed_exts}')
        
        return file
    
    def save(self, commit=True):
        pyq = super().save(commit=False)
        
        # Get or create semester based on the provided name and department
        department = self.cleaned_data['department']
        semester_name = self.cleaned_data['semester_name']
        subject_name = self.cleaned_data['subject_name']
        
        # Get or create semester
        semester, created = Semester.objects.get_or_create(
            name=semester_name,
            department=department,
            defaults={
                'number': 1,  # Default semester number
                'year': 1     # Default year
            }
        )
        
        # Get or create subject based on the provided name and semester
        subject, created = Subject.objects.get_or_create(
            name=subject_name,
            semester=semester,
            defaults={
                'code': subject_name.upper().replace(' ', '')[:10],  # Generate a code
                'credits': 3  # Default credits
            }
        )
        
        pyq.subject = subject
        if commit:
            pyq.save()
        return pyq


class PYQSearchForm(forms.Form):
    """Form for searching PYQs"""
    q = forms.CharField(
        max_length=100,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Search PYQs by title or description...'
        })
    )
    
    department = forms.ModelChoiceField(
        queryset=Department.objects.all(),
        required=False,
        empty_label="All Departments",
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    
    semester = forms.ModelChoiceField(
        queryset=Semester.objects.all(),
        required=False,
        empty_label="All Semesters",
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    
    subject = forms.ModelChoiceField(
        queryset=Subject.objects.all(),
        required=False,
        empty_label="All Subjects",
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    
    exam_type = forms.ChoiceField(
        choices=[('', 'All Exam Types')] + PYQ.EXAM_TYPE_CHOICES,
        required=False,
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    
    exam_year = forms.IntegerField(
        required=False,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': 'Filter by year',
            'min': 2000,
            'max': datetime.now().year + 1
        })
    )


class PYQFilterForm(forms.Form):
    """Form for filtering PYQs in list view"""
    SORT_CHOICES = [
        ('-exam_year', 'Recent Year First'),
        ('exam_year', 'Older Year First'),
        ('-created_at', 'Newest First'),
        ('created_at', 'Oldest First'),
        ('title', 'Title A-Z'),
        ('-title', 'Title Z-A'),
        ('-download_count', 'Most Downloaded')
    ]
    
    sort = forms.ChoiceField(
        choices=SORT_CHOICES,
        required=False,
        initial='-exam_year',
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    
    department = forms.ModelChoiceField(
        queryset=Department.objects.all(),
        required=False,
        empty_label="All Departments",
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    
    exam_type = forms.ChoiceField(
        choices=[('', 'All Exam Types')] + PYQ.EXAM_TYPE_CHOICES,
        required=False,
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    
    year_range = forms.ChoiceField(
        choices=[
            ('', 'All Years'),
            ('current', 'Current Year'),
            ('recent_3', 'Last 3 Years'),
            ('recent_5', 'Last 5 Years')
        ],
        required=False,
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    
    show_approved_only = forms.BooleanField(
        required=False,
        initial=True,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'})
    )
