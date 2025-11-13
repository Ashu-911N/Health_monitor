from django.urls import path
from . import views
from .api_views import receive_sensor_data

urlpatterns = [
    path('', views.role_login, name='role_login'),
    path('register/', views.register_user, name='register_user'),
    path('dashboard/', views.doctor_dashboard, name='dashboard'),
    path('user-dashboard/', views.user_dashboard, name='user_dashboard'),
    # path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('logout/', views.logout_view, name='logout'),
    path('api/sensor/', receive_sensor_data, name='sensor_api'),
]
