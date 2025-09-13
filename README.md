# University Notes Management System

A comprehensive Django-based web application for managing academic notes and previous year question papers (PYQs) in a university setting.

## Features

### User Authentication & Authorization
- **Three user roles**: Student, Teacher, Admin
- **Registration system** with role-based access control
- **Teacher approval system** - requires admin approval for teacher accounts
- **Profile management** - users can update their profiles
- **Password reset functionality**

### Notes Management
- **Upload notes** - students and teachers can upload academic notes
- **File format support** - PDF, DOC, DOCX, PPT, PPTX
- **Approval workflow** - admin moderation required before notes are visible
- **Search and filtering** by department, semester, subject
- **Download tracking** - counts how many times notes are downloaded
- **Like system** - users can like helpful notes
- **Comments system** - users can add comments and feedback

### PYQ (Previous Year Questions) Management
- **Upload PYQs** with exam year and type (Mid-term, Final, Quiz)
- **Categorization** by department, semester, and subject
- **Search and filter functionality**
- **Download tracking**
- **Admin moderation system**

### Admin Management
- **Custom admin dashboard** with system statistics
- **User management interface** - approve/disapprove teachers, activate/deactivate users
- **Content moderation** - approve/reject notes and PYQs
- **Department and subject management**
- **Analytics and reporting**

### Academic Structure
- **Department management** - Computer Science, Electrical Engineering, etc.
- **Semester system** - organized by department and semester number
- **Subject management** - subjects linked to specific semesters
- **Hierarchical organization** - Department → Semester → Subject → Notes/PYQs

## Technology Stack

- **Backend**: Django 5.2.6
- **Database**: SQLite (development), MongoDB ready (production)
- **Frontend**: Bootstrap 5, HTML5, JavaScript
- **Authentication**: Django's built-in auth system
- **File Handling**: Django file uploads with validation
- **AJAX**: Dynamic form loading for better UX

## Installation & Setup

### Prerequisites
- Python 3.8+
- Virtual environment (recommended)

### Setup Instructions

1. **Clone or create the project directory**:
   ```bash
   mkdir Note_mgmt
   cd Note_mgmt
   ```

2. **Create and activate virtual environment**:
   ```bash
   python -m venv notes_env
   
   # On Windows:
   notes_env\Scripts\activate
   
   # On Mac/Linux:
   source notes_env/bin/activate
   ```

3. **Install dependencies**:
   ```bash
   pip install django
   pip install pillow
   # Add other dependencies as needed
   ```

4. **Run database migrations**:
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

5. **Create superuser (admin)**:
   ```bash
   python manage.py createsuperuser
   ```

6. **Populate sample data** (optional):
   ```bash
   python manage.py populate_academic_data
   ```

7. **Run the development server**:
   ```bash
   python manage.py runserver
   ```

8. **Access the application**:
   - Main site: http://127.0.0.1:8000/
   - Admin panel: http://127.0.0.1:8000/admin/

## Project Structure

```
Note_mgmt/
├── authentication/          # User auth and profile management
├── dashboard/              # Role-based dashboards
├── notes/                  # Notes management app
├── pyqs/                   # PYQ management app
├── templates/              # HTML templates
│   ├── authentication/    
│   ├── dashboard/         
│   ├── notes/             
│   └── pyqs/              
├── media/                  # Uploaded files
├── static/                 # CSS, JS, images
└── notes_management/       # Main project settings
```

## Usage

### For Students
1. **Register** with student role
2. **Browse notes and PYQs** by department, semester, subject
3. **Search** for specific content
4. **Download** resources
5. **Like and comment** on helpful materials
6. **Upload** your own notes (after approval)

### For Teachers
1. **Register** with teacher role (requires admin approval)
2. **Upload notes and PYQs** for your subjects
3. **Track** download statistics
4. **Manage** your uploaded content
5. **View** student feedback through comments and likes

### For Admins
1. **Manage users** - approve teachers, activate/deactivate accounts
2. **Moderate content** - approve/reject notes and PYQs
3. **Manage academic structure** - departments, semesters, subjects
4. **Monitor system** - view statistics and user activity
5. **Configure** system settings through Django admin

## Key Files

- `manage.py` - Django management script
- `notes_management/settings.py` - Main configuration
- `notes_management/urls.py` - URL routing
- `authentication/models.py` - User model
- `notes/models.py` - Notes and academic models
- `pyqs/models.py` - PYQ models
- `templates/base.html` - Main template

## Management Commands

- `python manage.py populate_academic_data` - Populates sample departments, semesters, and subjects

## Security Features

- **File validation** - only allows specific file types
- **User permissions** - role-based access control
- **Content moderation** - admin approval required
- **Secure file uploads** - validation and sanitization
- **CSRF protection** - Django's built-in CSRF protection

## Future Enhancements

- **Email notifications** for approvals and updates
- **Advanced analytics** and reporting
- **Mobile application**
- **Integration** with learning management systems
- **Advanced search** with full-text indexing
- **File preview** functionality
- **Batch operations** for admins

## Contributing

This is an educational project. To contribute:
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

This project is for educational purposes. Please check with your institution regarding usage and distribution policies.

## Support

For issues or questions:
1. Check the Django documentation
2. Review the code comments
3. Test in a development environment first
4. Check console logs for error details

---

**Note**: This system is designed for educational use. For production deployment, additional security measures, monitoring, and performance optimizations should be implemented.
