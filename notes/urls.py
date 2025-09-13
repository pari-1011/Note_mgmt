from django.urls import path
from . import views

app_name = 'notes'

urlpatterns = [
    path('', views.notes_list, name='list'),
    path('upload/', views.upload_note, name='upload'),
    path('<int:pk>/', views.note_detail, name='detail'),
    path('<int:pk>/download/', views.download_note, name='download'),
    path('<int:pk>/like/', views.toggle_like, name='toggle_like'),
    path('<int:pk>/comment/', views.add_comment, name='add_comment'),
    path('search/', views.search_notes, name='search'),
    
]
