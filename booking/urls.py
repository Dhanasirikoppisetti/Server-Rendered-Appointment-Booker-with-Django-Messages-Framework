from django.urls import path
from django.contrib.auth.views import LoginView
from . import views

urlpatterns = [
    path('', views.appointment_list, name='appointment_list'),
    path('appointments/', views.appointment_list, name='appointment_list_alt'),
    path('appointments/create', views.AppointmentCreateView.as_view(), name='appointment_create'),
    path('appointments/new', views.AppointmentCreateView.as_view(), name='appointment_new'),
    path('appointments/<int:pk>/cancel', views.cancel_appointment, name='cancel_appointment'),
    path('appointments/<int:pk>/update', views.AppointmentUpdateView.as_view(), name='appointment_update'),
    path('appointments/protected/', views.protected_view, name='protected_view'),
    path('accounts/login/', LoginView.as_view(template_name='registration/login.html'), name='login'),
]
