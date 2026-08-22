# 📅 Appointment Booker (Django Messages & PRG Demo)

Welcome! This is a simple, server-rendered appointment booking web application built with Python and Django.

The main goal of this project is to show how to build smooth web forms using Django's **Messages Framework** and the **Post/Redirect/Get (PRG)** design pattern. It delivers clear feedback notifications (success, info, warning, and error alerts) that appear right after you take an action and automatically disappear when you refresh the page.

---

## 🌟 What You Can Do

- 🗓️ **Book Appointments**: Schedule a new appointment by picking a subject, date, and time.
- 📋 **View Schedule**: See all your scheduled and cancelled appointments in one clean table.
- 🔄 **Reschedule**: Change the date or time of an appointment. If you accidentally pick a time within 1 hour of another appointment, the app warns you and prevents scheduling conflicts!
- ❌ **Cancel Appointments**: Easily cancel any scheduled appointment with a single click.
- 🔒 **Security Notifications**: Try accessing a protected page without logging in to see how error alerts redirect you safely to the login screen.

---

## 💡 How It Works (In Simple Terms)

### 1. The Post/Redirect/Get (PRG) Pattern
Ever submitted a form on a website, refreshed the page, and got a scary browser prompt asking if you want to "resubmit form data"? PRG prevents that!
- **Post**: You submit a form (like booking a slot).
- **Redirect**: The server saves your data and immediately redirects your browser to a new page (`/appointments/`).
- **Get**: Your browser loads the new page safely. Refreshing now just reloads the view—it will **never** double-book your appointment.

### 2. Flash Messages
When you do something in the app (like scheduling or cancelling), Django saves a temporary "flash message" in your session. 
- The message pops up on your screen on the very next page you load.
- Once you see it, Django automatically clears it out. If you refresh the page, the message is gone so your screen stays clean.

---

## 🎨 Message Colors & Types

Django messages are mapped to custom CSS alert styles so you always know what just happened:

| Type | Color | Example Trigger |
|---|---|---|
| **SUCCESS** (Green) | `success` | "Your appointment was scheduled successfully!" |
| **INFO** (Blue) | `info` | "Appointment has been cancelled." |
| **WARNING** (Yellow) | `warning` | "Warning: The requested time is within 1 hour of another existing appointment." |
| **ERROR** (Red) | `danger` | "You must be logged in to view this page." |

---

## 🚀 Quick Start Guide

Getting the project up and running takes just a few seconds.

### Step 1: Open your terminal
Navigate to the project directory:
```bash
cd "Server-Rendered Appointment Booker with Django Messages Framework"
```

### Step 2: Set up the database
Run Django migrations to create the database tables:
```bash
python manage.py migrate
```

### Step 3: Start the server
Run the built-in development server:
```bash
python manage.py runserver
```

### Step 4: Open in your browser
Go to **`http://127.0.0.1:8000/appointments/`** in your web browser to start using the app!

---

## 🧪 Running Automated Tests

We built 6 automated unit tests to verify the entire message lifecycle, form validations, conflict warnings, and security redirects.

To run the test suite, simply type:
```bash
python manage.py test
```

You should see:
```
Ran 6 tests in 0.065s
OK
```

---

## 📁 Project Map

Here is a quick look at where everything lives:

```
├── appointment_project/      # Main project settings & custom message tag mapping
│   ├── settings.py
│   └── urls.py
│
├── booking/                  # Core application app
│   ├── models.py             # Appointment database schema
│   ├── forms.py              # Appointment form definition
│   ├── views.py              # Page logic, redirects & flash messages
│   ├── urls.py               # Page routes & endpoints
│   ├── templates/            # HTML templates with glassmorphism design
│   │   ├── base.html         # Main page layout & Google Fonts (Inter)
│   │   ├── partials/
│   │   │   └── _messages.html # Reusable message banner component
│   │   ├── booking/          # List, form, and protected views
│   │   └── registration/     # Login screen template
│   └── tests/
│       └── test_views.py     # Unit test suite verifying message consumption
│
├── manage.py                 # Django command-line tool
└── README.md                 # Project guide
```

---

*Built with Python, Django & Vanilla CSS.*
