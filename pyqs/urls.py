from django.urls import path
from . import views

app_name = 'pyqs'

urlpatterns = [
    path('', views.pyq_list, name='list'),
    path('upload/', views.upload_pyq, name='upload'),
    path('<int:pk>/', views.pyq_detail, name='detail'),
    path('<int:pk>/download/', views.download_pyq, name='download'),
    path('search/', views.search_pyqs, name='search'),
    
]
