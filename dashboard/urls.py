from django.urls import path
from . import views

app_name = 'dashboard'

urlpatterns = [
    path('', views.dashboard_redirect, name='dashboard_redirect'),
    path('student/', views.student_dashboard, name='student_dashboard'),
    path('teacher/', views.teacher_dashboard, name='teacher_dashboard'),
    path('admin/', views.admin_dashboard, name='admin_dashboard'),
    
    # Admin user management
    path('admin/users/', views.admin_users, name='admin_users'),
    path('admin/users/approve-teacher/<int:user_id>/', views.approve_teacher, name='approve_teacher'),
    path('admin/users/disapprove-teacher/<int:user_id>/', views.disapprove_teacher, name='disapprove_teacher'),
    path('admin/users/activate/<int:user_id>/', views.activate_user, name='activate_user'),
    path('admin/users/deactivate/<int:user_id>/', views.deactivate_user, name='deactivate_user'),
]
