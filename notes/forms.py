from django import forms
from django.core.exceptions import ValidationError
from .models import Note, Department, Semester, Subject, NoteComment
import os


class NoteUploadForm(forms.ModelForm):
    """Form for uploading notes"""
    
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
            'placeholder': 'Enter subject name (e.g., Data Structures, Mathematics I)'
        }),
        help_text='Enter the subject name manually'
    )
    
    class Meta:
        model = Note
        fields = ['title', 'description', 'file']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter note title',
                'maxlength': 200
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Brief description of the note (optional)'
            }),
            'file': forms.ClearableFileInput(attrs={
                'class': 'form-control',
                'accept': '.pdf,.doc,.docx,.ppt,.pptx,.txt,.jpg,.jpeg,.png,.gif,.bmp'
            })
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # If editing an existing note, populate the text fields
        if self.instance.pk and hasattr(self.instance, 'subject'):
            self.fields['department'].initial = self.instance.subject.semester.department
            self.fields['semester_name'].initial = self.instance.subject.semester.name
            self.fields['subject_name'].initial = self.instance.subject.name
    
    def clean_file(self):
        file = self.cleaned_data.get('file')
        if file:
            # Check file size (50MB limit)
            if file.size > 50 * 1024 * 1024:
                raise ValidationError('File size cannot exceed 50MB.')
            
            # Check file extension
            from django.conf import settings
            ext = os.path.splitext(file.name)[1].lower()
            if ext not in settings.ALLOWED_FILE_EXTENSIONS:
                allowed_exts = ', '.join(settings.ALLOWED_FILE_EXTENSIONS)
                raise ValidationError(f'File type not allowed. Allowed types: {allowed_exts}')
        
        return file
    
    def save(self, commit=True):
        note = super().save(commit=False)
        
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
        
        note.subject = subject
        if commit:
            note.save()
        return note


class NoteSearchForm(forms.Form):
    """Form for searching notes"""
    q = forms.CharField(
        max_length=100,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Search notes by title or description...'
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


class NoteCommentForm(forms.ModelForm):
    """Form for adding comments to notes"""
    
    class Meta:
        model = NoteComment
        fields = ['comment']
        widgets = {
            'comment': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Write your comment...'
            })
        }


class NoteFilterForm(forms.Form):
    """Form for filtering notes in list view"""
    SORT_CHOICES = [
        ('-created_at', 'Newest First'),
        ('created_at', 'Oldest First'),
        ('title', 'Title A-Z'),
        ('-title', 'Title Z-A'),
        ('-download_count', 'Most Downloaded'),
        ('-likes_count', 'Most Liked')
    ]
    
    sort = forms.ChoiceField(
        choices=SORT_CHOICES,
        required=False,
        initial='-created_at',
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    
    department = forms.ModelChoiceField(
        queryset=Department.objects.all(),
        required=False,
        empty_label="All Departments",
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    
    show_approved_only = forms.BooleanField(
        required=False,
        initial=True,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'})
    )
