from datetime import datetime, timedelta
from django.test import TestCase, Client
from django.utils import timezone
from django.conf import settings
from django.contrib.messages import constants as messages
from booking.models import Appointment
from booking.forms import AppointmentForm

class AppointmentViewTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.now = timezone.now()

    def test_appointment_model_and_form(self):
        """Verify Appointment model and AppointmentForm definition."""
        appt = Appointment.objects.create(
            subject="Doctor Consultation",
            datetime=self.now,
            status="Scheduled"
        )
        self.assertEqual(appt.subject, "Doctor Consultation")
        self.assertEqual(appt.status, "Scheduled")

        form = AppointmentForm(data={
            'subject': 'Dentist Checkup',
            'datetime': (self.now + timedelta(days=1)).strftime('%Y-%m-%dT%H:%M'),
            'status': 'Scheduled'
        })
        self.assertTrue(form.is_valid())

    def test_create_appointment_prg_and_message_consumption(self):
        """
        Verify POST /appointments/create implements PRG pattern, adds a SUCCESS message,
        renders the message on the first GET /appointments/, and consumes it so it does
        NOT appear on a second GET request to /appointments/.
        """
        target_time = (self.now + timedelta(days=2)).strftime('%Y-%m-%dT%H:%M')
        post_data = {
            'subject': 'Team Planning Meeting',
            'datetime': target_time,
            'status': 'Scheduled'
        }

        # 1. Send POST to /appointments/create
        response = self.client.post('/appointments/create', post_data)
        
        # Verify 302 Redirect to /appointments/
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, '/appointments/')

        # Verify DB record created
        self.assertEqual(Appointment.objects.count(), 1)
        appt = Appointment.objects.first()
        self.assertEqual(appt.subject, 'Team Planning Meeting')

        # 2. First GET request following redirect
        first_get_response = self.client.get('/appointments/')
        self.assertEqual(first_get_response.status_code, 200)
        first_content = first_get_response.content.decode('utf-8')
        
        # Assert success message is PRESENT on first GET
        self.assertIn('Your appointment was scheduled successfully!', first_content)
        self.assertIn('class="success"', first_content)

        # 3. Second GET request using the same client/session
        second_get_response = self.client.get('/appointments/')
        self.assertEqual(second_get_response.status_code, 200)
        second_content = second_get_response.content.decode('utf-8')

        # Assert success message is ABSENT on second GET (consumed)
        self.assertNotIn('Your appointment was scheduled successfully!', second_content)

    def test_cancel_appointment_info_message(self):
        """Verify POST /appointments/<id>/cancel updates status to Cancelled and adds INFO message."""
        appt = Appointment.objects.create(
            subject="Client Onboarding",
            datetime=self.now + timedelta(days=3),
            status="Scheduled"
        )

        # Send POST to cancel endpoint
        response = self.client.post(f'/appointments/{appt.id}/cancel')
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, '/appointments/')

        # Follow redirect and verify info message
        get_response = self.client.get('/appointments/')
        content = get_response.content.decode('utf-8')
        self.assertIn('Appointment has been cancelled.', content)
        self.assertIn('class="info"', content)

        # Verify DB update
        appt.refresh_from_db()
        self.assertEqual(appt.status, 'Cancelled')

    def test_update_appointment_warning_message_conflict(self):
        """
        Verify POST /appointments/<id>/update adds a WARNING message and re-renders form (200)
        without updating DB if the new time is within 1 hour of another existing appointment.
        """
        t1 = self.now + timedelta(days=1, hours=10)
        t2 = self.now + timedelta(days=1, hours=12)

        appt_a = Appointment.objects.create(subject="Project Sync A", datetime=t1, status="Scheduled")
        appt_b = Appointment.objects.create(subject="Project Sync B", datetime=t2, status="Scheduled")

        # Try to reschedule appt_a to 11:30 (30 mins before appt_b at 12:00 -> conflict!)
        conflict_time = (self.now + timedelta(days=1, hours=11, minutes=30)).strftime('%Y-%m-%dT%H:%M')
        update_data = {
            'subject': 'Project Sync A (Rescheduled)',
            'datetime': conflict_time,
            'status': 'Scheduled'
        }

        response = self.client.post(f'/appointments/{appt_a.id}/update', update_data)
        
        # Verify status code is 200 (not a redirect)
        self.assertEqual(response.status_code, 200)
        content = response.content.decode('utf-8')

        # Verify warning message in response
        self.assertIn('Warning: The requested time is within 1 hour of another existing appointment.', content)
        self.assertIn('class="warning"', content)

        # Verify appt_a datetime in DB was NOT changed
        appt_a.refresh_from_db()
        self.assertNotEqual(appt_a.datetime.strftime('%Y-%m-%dT%H:%M'), conflict_time)

    def test_protected_view_error_message(self):
        """Verify accessing a protected view as unauthenticated user redirects to login with ERROR message."""
        response = self.client.get('/appointments/protected/')
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, '/accounts/login/')

        login_response = self.client.get(response.url)
        self.assertEqual(login_response.status_code, 200)
        content = login_response.content.decode('utf-8')

        # Verify error message is present
        self.assertIn('You must be logged in to view this page.', content)
        self.assertIn('class="danger"', content)

    def test_message_tags_configuration(self):
        """Verify custom MESSAGE_TAGS dictionary in settings.py."""
        self.assertTrue(hasattr(settings, 'MESSAGE_TAGS'))
        msg_tags = getattr(settings, 'MESSAGE_TAGS')
        self.assertEqual(msg_tags.get(messages.SUCCESS), 'success')
        self.assertEqual(msg_tags.get(messages.INFO), 'info')
        self.assertEqual(msg_tags.get(messages.WARNING), 'warning')
        self.assertEqual(msg_tags.get(messages.ERROR), 'danger')
