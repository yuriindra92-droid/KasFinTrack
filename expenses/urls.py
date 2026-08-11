from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('user/', views.user_dashboard, name='user_dashboard'),
    path('admin/', views.admin_dashboard, name='admin_dashboard'),
    path('accountant/', views.accountant_dashboard, name='accountant_dashboard'),
    path('delete/<int:pk>/', views.delete_request, name='delete_request'),
]
