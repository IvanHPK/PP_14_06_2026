from django.urls import path
from . import views


urlpatterns = [
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    path('', views.index, name='index'),

    path('patients/', views.patients_data, name='patients_data'),
    path('appeals/', views.appeals_data, name='appeals_data'),
    path('services/', views.services_data, name='services_data'),
    path('provided-services/', views.provided_services_data, name='provided_services_data'),
    path('employees/', views.employees_data, name='employees_data'),
    path('users/', views.users_data, name='users_data'),
]