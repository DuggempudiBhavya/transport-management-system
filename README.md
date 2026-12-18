# Vignan Transport Hub — Transport Management System

A full-stack web application built with **Python (Flask)** and **SQLite** to manage campus transportation, user authentication, and bus tracking.

## Features
- **User Authentication:** Registration, login, and password recovery flow (`register.html`, `login.html`, `forgot_password.html`).
- **Interactive Dashboard:** Central portal for managing and viewing transport details (`dashboard.html`).
- **Bus Tracking:** Dedicated tracking interface for campus routes (`tracking.html`).
- **Responsive UI:** Custom styling and client-side interactivity using HTML, CSS, and JavaScript.

## Tech Stack
- **Backend:** Python, Flask
- **Database:** SQLite (`database.db`)
- **Frontend:** HTML5, CSS3, JavaScript

## Project Structure
```text
transport-management-system/
├── app.py
├── database.db
├── requirements.txt
├── static/
│   ├── css/style.css
│   ├── images/bus-bg.jpeg
│   └── js/script.js
└── templates/
    ├── dashboard.html
    ├── forgot_password.html
    ├── login.html
    ├── register.html
    └── tracking.html
