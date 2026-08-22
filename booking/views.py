from datetime import timedelta
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.views import View
from django.contrib.auth.views import LoginView
from .models import Appointment
from .forms import AppointmentForm

def appointment_list(request):
    appointments = Appointment.objects.all().order_by('datetime')
    return render(request, 'booking/appointment_list.html', {'appointments': appointments})

class AppointmentCreateView(View):
    def get(self, request):
        form = AppointmentForm()
        return render(request, 'booking/appointment_form.html', {'form': form, 'title': 'Schedule New Appointment'})

    def post(self, request):
        form = AppointmentForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Your appointment was scheduled successfully!')
            return redirect('/appointments/')
        return render(request, 'booking/appointment_form.html', {'form': form, 'title': 'Schedule New Appointment'}, status=200)

def cancel_appointment(request, pk):
    if request.method == 'POST':
        appointment = get_object_or_404(Appointment, pk=pk)
        appointment.status = 'Cancelled'
        appointment.save()
        messages.info(request, 'Appointment has been cancelled.')
        return redirect('/appointments/')
    return redirect('/appointments/')

class AppointmentUpdateView(View):
    def get(self, request, pk):
        appointment = get_object_or_404(Appointment, pk=pk)
        form = AppointmentForm(instance=appointment)
        return render(request, 'booking/appointment_form.html', {'form': form, 'appointment': appointment, 'title': 'Reschedule Appointment'})

    def post(self, request, pk):
        appointment = get_object_or_404(Appointment, pk=pk)
        form = AppointmentForm(request.POST, instance=appointment)
        if form.is_valid():
            new_dt = form.cleaned_data['datetime']
            # Check for conflict within 1 hour with other appointments
            other_appointments = Appointment.objects.exclude(pk=pk)
            has_conflict = False
            for other in other_appointments:
                time_diff = abs((new_dt - other.datetime).total_seconds())
                if time_diff < 3600:  # within 3600 seconds (1 hour)
                    has_conflict = True
                    break
            
            if has_conflict:
                messages.warning(request, 'Warning: The requested time is within 1 hour of another existing appointment.')
                # Do NOT save the change, re-render form with status 200
                return render(request, 'booking/appointment_form.html', {
                    'form': form,
                    'appointment': appointment,
                    'title': 'Reschedule Appointment'
                }, status=200)
            
            form.save()
            messages.success(request, 'Appointment rescheduled successfully!')
            return redirect('/appointments/')
        
        return render(request, 'booking/appointment_form.html', {
            'form': form,
            'appointment': appointment,
            'title': 'Reschedule Appointment'
        }, status=200)

def protected_view(request):
    if not request.user.is_authenticated:
        messages.error(request, 'You must be logged in to view this page.')
        return redirect('/accounts/login/')
    return render(request, 'booking/protected.html')
