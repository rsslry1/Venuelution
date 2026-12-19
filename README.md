# Cultural Venue and Equipment Booking Management System

## Project Title

**Cultural Venue and Equipment Booking Management System**

## Project Overview

The Cultural Venue and Equipment Booking Management System is a database-driven web application for managing venue reservations and equipment allocations for cultural and community events.

The system addresses the difficulty of coordinating venue availability, equipment inventory, approval requests, schedules, and booking records through separate or manual processes. It is intended for residents or event organizers, venue administrators, equipment administrators, and system administrators.

The application provides a centralized booking workflow, prevents scheduling conflicts and equipment over-allocation, sends booking notifications, and maintains activity and reporting records.

## Project Objectives

### General Objective

To develop a centralized Django-based application that manages cultural venue reservations and equipment scheduling accurately and efficiently.

### Specific Objectives

- Provide role-based authentication and account management.
- Allow residents to submit venue and equipment booking requests.
- Check venue capacity and prevent conflicting venue reservations.
- Check and control equipment availability, reservations, and usage.
- Implement a clear approval and cancellation workflow.
- Record notifications and activity history for accountability.
- Generate booking, venue, and equipment reports.
- Use relational database concepts, model validation, transactions, and stored procedures.

## Student Information

| Information | Details |
|---|---|
| Full Name | Russel Rey F. Lupian |
| Course | Master in Information Technology |
| Year and Section | 1A |

## Features

### User Authentication and Role Management

- Login and logout
- Public account registration with administrator activation
- Role-based access for residents, venue administrators, equipment administrators, and application administrators
- Protected routes and Django CSRF protection

### Booking Management

- Submit booking requests with event name, purpose, attendee count, venue, date, and time
- View personal booking history and upcoming bookings
- Track booking status, approval details, and cancellation requests
- Prevent past-date bookings, invalid time ranges, venue conflicts, and capacity violations
- Submit cancellation requests and review them through the administrative queue

### Venue Management

- Add, update, activate, and deactivate venues
- Manage venue capacity and venue images
- Display venue availability and schedule information

### Equipment Management

- Manage equipment categories and inventory
- Track total, reserved, and in-use quantities
- Activate or deactivate equipment
- Select multiple equipment items and quantities in a booking
- Prevent requested quantities from exceeding available inventory

### Approval and Allocation Workflow

1. A resident submits a booking.
2. The venue administrator approves or rejects the venue request.
3. An approved booking moves to equipment review.
4. The equipment administrator reserves the requested inventory.
5. The booking becomes confirmed or follows the cancellation process.
6. The system updates inventory and records activity history.

### Notifications and Reports

- Booking status notifications
- Read and unread notification states
- Booking cancellation and approval history
- Administrative booking reports
- Calendar, queue, inventory, and activity views

## Technologies Used

| Technology | Use |
|---|---|
| Python | Main programming language |
| Django 5.2 | Web framework and application architecture |
| HTML5 | Page structure |
| CSS | Application styling and responsive layout |
| JavaScript | Client-side interactions |
| MySQL 8+ | Relational database |
| MySQL Workbench | Database administration and schema/procedure management |
| Django ORM | Models, relationships, migrations, and database queries |
| Stored Procedures | Transactional equipment reservation |
| Git | Source control |
| GitHub | Repository hosting |

## Software Design

### System Architecture

The application uses Django's Model-Template-View architecture with separate apps for accounts, venues, equipment, bookings, and notifications.

- **Models** define database entities and relationships.
- **Views** implement authentication, authorization, workflows, and HTTP operations.
- **Templates** render role-specific user interfaces.
- **Forms** validate user input.
- **Services** isolate transaction logic.
- **Migrations** manage database schema changes.
- **Static and media files** provide styling, scripts, and uploaded images.

### Design Patterns

#### Creational Patterns

- **Factory Method:** Django's object and user creation mechanisms, model managers, and form/model factories create `User`, venue, equipment, booking, and notification objects consistently.
- **Singleton:** Django provides a single application settings configuration through `django.conf.settings`, which centralizes database, security, template, and application configuration.

#### Structural Patterns

- **Facade:** The booking service module provides a simplified interface for the more complex MySQL stored procedure and transaction operations.
- **Layered Architecture:** Models, forms, views, templates, services, and URL routing divide the system into separate structural layers.
- **Adapter:** Django's database API and stored-procedure calls act as an adapter between application logic and the MySQL database.
- **Composite/Collection Organization:** Separate Django apps compose the complete system while each app manages a related responsibility.

#### Behavioral Patterns

- **State:** A `Booking` moves through defined statuses, including pending, venue-approved, equipment-review, equipment-ready, confirmed, cancellation, and rejection states.
- **Observer:** Django signals are used to trigger related actions, such as account or notification behavior, when application events occur.
- **Strategy:** Role-specific views and permission checks select the behavior available to each resident or administrative role.
- **Template Method:** Django's view, form, model, authentication, and framework request-processing mechanisms define reusable processing steps that application-specific code extends.

### SOLID Principles

- **Single Responsibility Principle:** Django apps separate account, venue, equipment, booking, and notification responsibilities.
- **Open/Closed Principle:** Django models, views, and reusable service functions can be extended for new behavior without replacing existing modules.
- **Liskov Substitution Principle:** Django's framework base classes and role-related objects maintain compatible interfaces when specialized behavior is implemented.
- **Interface Segregation Principle:** Each app exposes focused URLs, views, forms, and service operations for its specific domain rather than one large general interface.
- **Dependency Inversion Principle:** Application workflows depend on Django abstractions such as the ORM and database connection interface instead of directly managing database implementation details in most user-facing views.

### Object-Oriented Principles and Database Design

- Model-Template-View organization
- Role-based access control
- Encapsulation through Django model fields and methods
- Object-oriented Django models
- Separation of concerns between apps
- Foreign-key relationships and protected records
- Transactional inventory updates
- Validation at the model and form levels
- Unique constraints for booking equipment entries

### Main Roles

- **Resident:** submits and monitors bookings.
- **Venue Administrator:** reviews and approves or rejects venue requests.
- **Equipment Administrator:** reviews, reserves, and releases equipment.
- **Administrator:** manages accounts, venues, equipment, reports, and activity records.

### Database and Workflow Design

The core relationships connect users to accounts and bookings, venues to bookings, and equipment categories and items to booking equipment records. Booking statuses move a request through pending, venue approval, equipment review, equipment preparation, confirmation, cancellation, or rejection stages.

The `sp_reserve_booking_equipment` MySQL stored procedure locks the booking and inventory records, validates availability, and reserves equipment in one transaction.

### UML Diagrams

#### Use Case Diagram

![Use Case Diagram](UML%20Diagram%20Files/1.%20Use%20Casee.png)

#### Class Diagram

![Class Diagram](UML%20Diagram%20Files/2.%20Class%20Diagram.png)

#### Entity Relationship Diagram

![Entity Relationship Diagram](UML%20Diagram%20Files/3.%20ERD%20diagram.png)

#### System Architecture

![System Architecture](UML%20Diagram%20Files/4.%20System%20Architecture.png)

#### Sequence Diagram

![Booking Venue Sequence Diagram](UML%20Diagram%20Files/5.%20Booking%20-%20Sequence%20Diagram.png)

![Reservation Equipment Sequence Diagram](UML%20Diagram%20Files/6.%20Equipment%20-%20Sequence%20Diagram.png)

#### Activity Diagram

![Activity Diagram](UML%20Diagram%20Files/7.%20venuelution_activity.drawio.png)

## Installation and Setup Instructions

### Prerequisites

- Python 3.10 or later
- MySQL 8 or later
- Git
- MySQL Workbench is recommended

### 1. Clone the Repository

```bash
git clone https://github.com/rsslry1/Venuelution.git
cd Venuelution
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

On macOS or Linux:

```bash
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure MySQL

Create the database:

```sql
CREATE DATABASE db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

Then update the database settings in [settings.py](src/project/settings.py) if needed:

```python
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.mysql",
        "NAME": "db",
        "USER": "root",
        "PASSWORD": "<database-password>",
        "HOST": "localhost",
        "PORT": "3306",
    }
}
```

Do not commit real database passwords. The current default credentials in `settings.py` are intended only for local development and should be changed before deployment.

### 5. Apply Migrations

```bash
cd src
python manage.py makemigrations
python manage.py migrate
```

### 6. Install the Stored Procedure

From MySQL Workbench or the MySQL client, run:

```text
database/procedures.sql
```

The procedure must be installed after the Django migrations create the application tables.

### 7. Create an Administrator Account

```bash
python manage.py createsuperuser
```

Create the account with a strong password and assign the administrator role through the account management interface or Django admin.

### 8. Run the Application

```bash
python manage.py runserver
```

Open:

```text
http://127.0.0.1:8000/
```

The application redirects to the login page.

## Screenshots

Add final deployment screenshots to this section before project submission. Recommended screenshots:

### Login Screen

![login interface](Documentation/img/login.png) 
![Account registration](Documentation/img/account_creation.png)

### Resident Dashboard

![Resident dashboard](Documentation/img/resident_dashboard.png) 


### Booking Management

![Booking Request](Documentation/img/booking_request.png) 

### Venue and Equipment Management

![Venue Admin Dashboard](Documentation/img/venue_dashboard.png) 
![Venue Request Management](Documentation/img/venue_request.png) 

### Administrative Screens

![Venue Admin Dashboard](Documentation/img/venue_dashboard.png) 
![Account Management](Documentation/img/account_management.png)

### Calendar

![Calendar of Activities](Documentation/img/calendar.png)

## Known Limitations

- Database credentials are currently stored directly in Django settings for local development and are not yet managed through environment variables.
- Final UI screenshots are not included until captured from the deployed application.
- The workflow is designed for a fixed set of roles; custom role permissions may require additional configuration.
- Notifications are currently stored and shown within the application rather than sent through email or push services.
- Availability is checked within the application and database transaction, but external calendar synchronization is not provided.
- The project requires a running MySQL server and the stored procedure must be installed manually.
- Automated test coverage may not cover every role, status transition, and browser-specific scenario.

## Future Improvements

- Move database and security settings completely to environment variables.
- Add email, SMS, or push notifications.
- Add online payment and refundable deposit handling.
- Add QR code-based booking verification and equipment release.
- Add advanced analytics and exportable PDF or Excel reports.
- Add calendar integration and event reminders.
- Improve responsive and accessibility features.
- Add automated CI/CD testing and deployment.
- Support recurring bookings and waitlists.
- Add optional photo or document attachments for event proposals.
