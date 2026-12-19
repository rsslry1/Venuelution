# Venuelution — UML & System Architecture Diagrams (Reference-Aligned)

Design documentation for the **Cultural Venue and Equipment Booking Management System (`Venuelution`)**, grounded in the Django 5.2 source code (`src/`), migrations, and MySQL 8+ SQL definitions (`database/`), and aligned strictly with the **CIT-University Topic 05: Unified Modeling Language (UML)** reference lecture conventions.

## Alignment with Reference Slides (Topic 05: UML)

| Lecture View (pp. 16, 41–42) | Diagram Included | Reference Conventions Applied |
|---|---|---|
| **Requirements** (pp. 43–69) | Use Case Diagram + Actor–Goal Table + Fully Dressed Spec | System boundary, verb-named use cases, CRUD collapsed to `Manage <X>`, actor generalization, undirected solid associations (`---`), secondary system actors (`«actor»`), multiplicities, corrected `«include»` / `«extend»` arrow directions |
| **System Structure** (pp. 17–25, 70–84) | Class Diagram | 3-compartment boxes, visibility prefixes (`+`, `-`, `#`), `name : type` attribute/operation syntax, generalization (`--\|>`), association (`--`), aggregation (`o--`), composition (`*--`), multiplicities & role names |
| **Database Design** (companion to UML) | Entity Relationship Diagram (ERD) | Physical MySQL 8+ schema (`auth_user` + app tables), PK/FK/UK constraints, Crow's Foot cardinalities, migration-updated columns (`returned_at`, `notifications_activitylog`) |
| **Architecture / Deployment** (pp. 19, 21, 23) | System Architecture (Package / Component / Deployment View) | `«device»`, `«executionEnvironment»`, `«package»`, `«component»`, `«node»`, `«artifact»`, `«service»`, dependency arrows, protocol labels |
| **System Behavior — Interactions** (pp. 35–36, 85–100) | Sequence Diagrams (2 focused views) | Left-to-right object order, lifelines, activation bars, hierarchical Dewey numbering (`1:`, `1.1:`, `1.1.1:`), call/return/self/`«create»` messages, `loop`/`alt`/`opt` fragments with `[guard]` expressions |
| **System Behavior — Flow** (pp. 27–28, 101–107) | Activity Diagram | Swimlanes by role/component, initial & final nodes, `[guard]` expressions, decision & merge diamonds, fork/join bars for parallel audit logging & notification dispatch, object-state annotations |

> [!NOTE]
> Per the lecture taxonomy (p. 16), the **ERD** is a relational database modeling diagram rather than one of the 14 UML diagrams; it complements the UML **Class Diagram** by showing the exact physical MySQL 8+ tables created by Django migrations (`0001`–`0005`).

---

## 1. Use Case Model (Requirements View)

### 1.1 System Boundary & Actor–Goal Table (pp. 52–54)

**System Boundary:** `Venuelution` (Cultural Venue and Equipment Booking Management System)

| Actor | Classification | User Goals |
|---|---|---|
| **Public Guest** | Primary (human) | Register resident account, log in, check venue availability |
| **Authenticated User** | Abstract generalization (human) | Log in, log out, view role dashboard, check venue/equipment availability, view event calendar, manage notifications, view role-scoped activity history |
| **Resident** | Primary (specializes Authenticated User) | Submit booking request (optionally selecting equipment), view my bookings, request booking cancellation |
| **Venue Admin** *(Cultural Dept.)* | Primary (specializes Authenticated User) | Review venue request queue, approve or reject venue requests |
| **Equipment Admin** *(ICONS Dept.)* | Primary (specializes Authenticated User) | Review equipment queue, mark equipment ready (reserves stock), manage inventory, process equipment returns |
| **Administrator** | Primary (specializes Authenticated User) | Manage users (create/edit/activate/deactivate/assign roles), manage venues, manage equipment, manage inventory, process equipment returns, review cancellation requests, view reports |
| **Django Superuser** | Primary (specializes Administrator) | All Administrator goals plus access to Django Admin Panel (`/admin/`) |
| **Email Backend** | Secondary (`«actor»` system) | Deliver outbound booking notification emails |
| **MySQL Database** | Secondary (`«actor»` system) | Execute transactional stored procedure (`sp_reserve_booking_equipment`) and persist relational records |

### 1.2 Use Case Diagram (pp. 55–68)

Key fixes and alignments applied from the slides:
- Verb-led names (`Submit Booking Request`, `Manage Users`, `Manage Venues`, `Manage Equipment`, `Manage Inventory`) collapsing CRUD goals into `Manage <X>` (p. 55).
- **Undirected solid lines** (`---`) for actor–use case associations (pp. 59, 66).
- **Actor generalization** (`-->|"generalizes"|` in Mermaid flowchart; hollow triangle `--|>` in standard UML) from concrete roles to `Authenticated User` and from `Django Superuser` to `Administrator` (pp. 63–64).
- **Corrected `«extend»` arrow direction**: `Select Equipment Items` **extends** `Submit Booking Request`, so the dashed arrow points **from the extending use case to the base use case** (`Select Equipment Items -.->|"«extend»"| Submit Booking Request`, pp. 63, 68).
- **Correct `«include»` arrow direction**: dashed arrow points **from the base use case to the required included use case** (pp. 63–64).
- Secondary system actors placed on the **right side** outside the system boundary using `«actor»` notation (pp. 62, 64).

```mermaid
flowchart LR
    subgraph PrimaryActors["Primary Actors"]
        direction TB
        Guest["Public Guest"]
        AuthUser["Authenticated User"]
        Resident["Resident"]
        VenueAdmin["Venue Admin (Cultural Dept.)"]
        EquipAdmin["Equipment Admin (ICONS Dept.)"]
        Admin["Administrator"]
        Superuser["Django Superuser"]
    end

    subgraph VenuelutionBoundary["Venuelution System Boundary"]
        direction TB

        subgraph SharedUC["Shared & Authentication Use Cases"]
            UC_Register(["Register Account"])
            UC_Login(["Log In"])
            UC_Logout(["Log Out"])
            UC_Dashboard(["View Dashboard"])
            UC_VenueAvail(["Check Venue Availability"])
            UC_EquipAvail(["Check Equipment Availability"])
            UC_Calendar(["View Event Calendar"])
            UC_Notif(["Manage Notifications"])
            UC_History(["View Activity History"])
        end

        subgraph BookingUC["Booking & Approval Use Cases"]
            UC_SubmitBook(["Submit Booking Request"])
            UC_SelectEquip(["Select Equipment Items"])
            UC_MyBook(["View My Bookings"])
            UC_ReqCancel(["Request Cancellation"])
            UC_ReviewVenue(["Review Venue Request"])
            UC_PrepareEquip(["Prepare & Reserve Equipment"])
            UC_ReviewCancel(["Review Cancellation Request"])
        end

        subgraph AdminUC["Management & Reporting Use Cases"]
            UC_ManageUsers(["Manage Users"])
            UC_ManageVenues(["Manage Venues"])
            UC_ManageEquip(["Manage Equipment"])
            UC_ManageInv(["Manage Inventory"])
            UC_ReturnEquip(["Return Allocated Equipment"])
            UC_ViewReports(["View Reports"])
            UC_DjangoAdmin(["Administer via Django Admin"])
        end

        subgraph IncludedUC["Shared System Sub-Use Cases"]
            UC_DispatchNotif(["Send Notification"])
            UC_LogActivity(["Record Activity Log"])
        end
    end

    subgraph SecondaryActors["Secondary System Actors"]
        direction TB
        EmailActor["«actor» Email Backend"]
        DBActor["«actor» MySQL Database"]
    end

    Resident -->|"generalizes"| AuthUser
    VenueAdmin -->|"generalizes"| AuthUser
    EquipAdmin -->|"generalizes"| AuthUser
    Admin -->|"generalizes"| AuthUser
    Superuser -->|"generalizes"| Admin

    Guest --- UC_Register
    Guest --- UC_Login
    Guest --- UC_VenueAvail

    AuthUser --- UC_Login
    AuthUser --- UC_Logout
    AuthUser --- UC_Dashboard
    AuthUser --- UC_VenueAvail
    AuthUser --- UC_EquipAvail
    AuthUser --- UC_Calendar
    AuthUser --- UC_Notif
    AuthUser --- UC_History

    Resident ---|"1   0..*"| UC_SubmitBook
    Resident --- UC_MyBook
    Resident --- UC_ReqCancel

    VenueAdmin --- UC_ReviewVenue

    EquipAdmin --- UC_PrepareEquip
    EquipAdmin --- UC_ManageInv
    EquipAdmin --- UC_ReturnEquip

    Admin --- UC_ManageUsers
    Admin --- UC_ManageVenues
    Admin --- UC_ManageEquip
    Admin --- UC_ManageInv
    Admin --- UC_ReturnEquip
    Admin --- UC_ReviewCancel
    Admin --- UC_ViewReports

    Superuser --- UC_DjangoAdmin

    UC_SelectEquip -.->|"«extend»"| UC_SubmitBook

    UC_SubmitBook -.->|"«include»"| UC_DispatchNotif
    UC_ReviewVenue -.->|"«include»"| UC_DispatchNotif
    UC_PrepareEquip -.->|"«include»"| UC_DispatchNotif
    UC_ReqCancel -.->|"«include»"| UC_DispatchNotif
    UC_ReviewCancel -.->|"«include»"| UC_DispatchNotif

    UC_SubmitBook -.->|"«include»"| UC_LogActivity
    UC_ReviewVenue -.->|"«include»"| UC_LogActivity
    UC_PrepareEquip -.->|"«include»"| UC_LogActivity
    UC_ReqCancel -.->|"«include»"| UC_LogActivity
    UC_ReviewCancel -.->|"«include»"| UC_LogActivity
    UC_ReturnEquip -.->|"«include»"| UC_LogActivity
    UC_ManageInv -.->|"«include»"| UC_LogActivity
    UC_ManageVenues -.->|"«include»"| UC_LogActivity

    UC_DispatchNotif --- EmailActor
    UC_PrepareEquip --- DBActor
    UC_SubmitBook --- DBActor
    UC_ReviewCancel --- DBActor
```

> [!TIP]
> `Manage Users` collapses creating, editing, activating, deactivating, and assigning user roles. `Manage Venues` collapses listing and adding venues. `Manage Equipment` collapses managing categories and equipment items. `Manage Notifications` collapses reading the inbox and marking notifications read / all read.

### 1.3 Fully Dressed Use Case Specification (p. 51)

**Use Case UC-01: Submit and Process Booking Request**

- **Primary Actor:** Resident *(collaborating actors: Venue Admin, Equipment Admin, Administrator)*
- **Stakeholders and Interests:**
  - **Resident:** Wants to reserve an available cultural venue and optional equipment quickly without double-booking conflicts, and receive timely status updates.
  - **Venue Admin (Cultural Dept.):** Wants clear visibility of date/time, event purpose, attendee capacity, and conflicts before approving or rejecting venue usage.
  - **Equipment Admin (ICONS Dept.):** Wants accurate inventory reservations with protection against over-allocation and clear return tracking.
  - **Administrator:** Wants accountable audit trails, cancellation control, and reporting across all venues and equipment.
- **Preconditions:**
  - Resident account is registered, activated (`is_active = True`), and authenticated.
  - At least one active `Venue` exists.
- **Success Guarantee (Postconditions):**
  - Booking record is persisted in MySQL with a valid terminal/active status (`confirmed`, `equipment_ready`, `venue_rejected`, or `cancelled`).
  - Requested equipment quantities are atomically reserved (or released upon return/cancellation).
  - Relevant users receive in-app `Notification` records (and email if `recipient.email` is set).
  - Auditable `ActivityLog` entries record every state transition.
- **Main Success Scenario (Basic Flow):**
  1. Resident opens `/bookings/new/` and enters venue, event name, purpose, expected attendees, start date/time, and end date/time.
  2. *(Optional)* Resident selects one or more equipment items and quantities via the inline formset.
  3. System validates form inputs and executes `Booking.full_clean()` (future date, `end_at > start_at`, capacity check, no overlapping blocking bookings, no duplicate equipment items).
  4. System saves `Booking` with `status = 'pending'`, saves `BookingEquipment` rows, logs `Booking requested`, and dispatches notifications via `post_save` signal to the Resident, Venue Admins, and Administrators.
  5. Venue Admin opens `/bookings/venue/` and approves the request.
  6. If equipment was requested, system sets `status = 'equipment_review'` and notifies Equipment Admins; otherwise, system sets `status = 'confirmed'`.
  7. Equipment Admin opens `/bookings/equipment/` and marks equipment ready.
  8. System invokes MySQL stored procedure `sp_reserve_booking_equipment(booking_id)`, locking booking and equipment rows, validating available stock, and incrementing `reserved_quantity`.
  9. System sets `status = 'equipment_ready'`, logs `Equipment prepared`, and notifies the Resident.
  10. After the event concludes, Equipment Admin records equipment return via `/equipment/allocations/<pk>/return/`, decrementing `reserved_quantity` and setting `returned_at`.
- **Extensions (Alternative Flows):**
  - **3a. Validation fails (past date, end ≤ start, exceeds capacity, conflict, duplicate item):** System rolls back and displays inline validation errors on the booking form.
  - **5a. Venue Admin rejects the request:** System requires a rejection reason, sets `status = 'venue_rejected'`, logs `Venue request rejected`, and notifies the Resident.
  - **8a. Insufficient equipment stock in `sp_reserve_booking_equipment`:** MySQL rolls back the transaction and raises `SQLSTATE '45000'`. Service raises `ValidationError`; booking remains in `equipment_review`.
  - **Any active status — Resident requests cancellation:** Resident submits a reason; system stores `status_before_cancellation`, sets `status = 'cancellation_requested'`, and notifies Administrators.
    - **Admin approves cancellation:** System calls `release_booking_equipment()` (decrements `reserved_quantity` for unreturned items), sets `status = 'cancelled'`, records reviewer and timestamp, logs activity, and notifies Resident.
    - **Admin declines cancellation:** System restores `status_before_cancellation` (or `confirmed`), clears `status_before_cancellation`, records reviewer and timestamp, logs activity, and notifies Resident.

---

## 2. Class Diagram (System Structure View, pp. 18, 70–84)

Uses **3-compartment UML class boxes**, explicit **visibility prefixes** (`+` public, `-` private, `#` protected), **`name : type` syntax**, **generalization** (`--|>`) from Django's `Model`, **aggregation** (`o--`), **composition** (`*--`), **association** (`--`), and **multiplicities** at both ends.

```mermaid
classDiagram
    class Model {
        <<abstract>>
        +pk : int
        +save() void
        +delete() void
        +full_clean() void
    }

    class User {
        +id : int
        +username : str
        -password : str
        +first_name : str
        +last_name : str
        +email : str
        +is_staff : bool
        +is_active : bool
        +is_superuser : bool
        +date_joined : datetime
        +last_login : datetime
    }

    class AccountProfile {
        +id : int
        +role : Role
        +__str__() str
    }

    class Role {
        <<enumeration>>
        RESIDENT = "resident"
        VENUE_ADMIN = "venue_admin"
        EQUIPMENT_ADMIN = "equipment_admin"
        ADMINISTRATOR = "administrator"
    }

    class Venue {
        +id : int
        +name : str
        +capacity : int
        +image : FileField
        +is_active : bool
        +created_at : datetime
        +updated_at : datetime
        +__str__() str
    }

    class EquipmentCategory {
        +id : int
        +name : str
        +__str__() str
    }

    class Equipment {
        +id : int
        +name : str
        +image : FileField
        +total_quantity : int
        +reserved_quantity : int
        +in_use_quantity : int
        +is_active : bool
        +available_quantity() int
        +clean() void
        +__str__() str
    }

    class Booking {
        +id : int
        +event_name : str
        +purpose : str
        +expected_attendees : int
        +start_at : datetime
        +end_at : datetime
        +status : BookingStatus
        +rejection_reason : str
        +cancellation_reason : str
        +status_before_cancellation : BookingStatus
        +cancellation_reviewed_at : datetime
        +created_at : datetime
        +updated_at : datetime
        +clean() void
        +__str__() str
    }

    class BookingStatus {
        <<enumeration>>
        PENDING = "pending"
        VENUE_APPROVED = "venue_approved"
        VENUE_REJECTED = "venue_rejected"
        EQUIPMENT_REVIEW = "equipment_review"
        EQUIPMENT_READY = "equipment_ready"
        CONFIRMED = "confirmed"
        CANCELLATION_REQUESTED = "cancellation_requested"
        CANCELLED = "cancelled"
    }

    class BookingEquipment {
        +id : int
        +quantity : int
        +returned_at : datetime
        +clean() void
        +__str__() str
    }

    class Notification {
        +id : int
        +title : str
        +message : str
        +is_read : bool
        +created_at : datetime
        +__str__() str
    }

    class ActivityLog {
        +id : int
        +action : str
        +scope : ActivityScope
        +description : str
        +created_at : datetime
        +__str__() str
    }

    class ActivityScope {
        <<enumeration>>
        BOOKING = "booking"
        VENUE = "venue"
        EQUIPMENT = "equipment"
        INVENTORY = "inventory"
        SYSTEM = "system"
    }

    class BookingService {
        <<service>>
        +reserve_booking_equipment(booking : Booking) void
        +release_booking_equipment(booking : Booking) void
    }

    class NotificationService {
        <<service>>
        +notify(recipient : User, title : str, message : str, booking : Booking) Notification
        +notify_users(users : QuerySet, title : str, message : str, booking : Booking) void
        +log_activity(actor : User, action : str, description : str, booking : Booking, equipment : Equipment, scope : str) ActivityLog
    }

    class BookingSignalHandler {
        <<observer>>
        +remember_booking_status(sender : type, instance : Booking) void
        +create_booking_notification(sender : type, instance : Booking, created : bool) void
    }

    class AccountSignalHandler {
        <<observer>>
        +create_account_profile(sender : type, instance : User, created : bool) void
    }

    class PermissionPolicy {
        <<utility>>
        +has_role(user : User, roles : tuple) bool
        +is_application_administrator(user : User) bool
        +role_required(roles : tuple) callable
    }

    Model <|-- AccountProfile
    Model <|-- Venue
    Model <|-- EquipmentCategory
    Model <|-- Equipment
    Model <|-- Booking
    Model <|-- BookingEquipment
    Model <|-- Notification
    Model <|-- ActivityLog

    User "1" *-- "1" AccountProfile : owns
    AccountProfile "1" --> "1" Role : role
    User "1" -- "0..*" Booking : resident
    User "0..1" -- "0..*" Booking : cancellation_reviewed_by
    Venue "1" -- "0..*" Booking : hosts
    Booking "1" --> "1" BookingStatus : status
    Booking "1" *-- "0..*" BookingEquipment : equipment_requests
    EquipmentCategory "1" o-- "0..*" Equipment : classifies
    Equipment "1" -- "0..*" BookingEquipment : booking_requests
    User "1" *-- "0..*" Notification : recipient
    Booking "0..1" *-- "0..*" Notification : booking
    User "0..1" -- "0..*" ActivityLog : actor
    Booking "0..1" *-- "0..*" ActivityLog : booking
    Equipment "0..1" -- "0..*" ActivityLog : equipment
    ActivityLog "1" --> "1" ActivityScope : scope

    BookingService ..> Booking : reserves/releases for
    BookingService ..> Equipment : locks & updates
    BookingSignalHandler ..> Booking : observes
    BookingSignalHandler ..> NotificationService : invokes
    AccountSignalHandler ..> User : observes
    AccountSignalHandler ..> AccountProfile : creates
    NotificationService ..> Notification : creates
    NotificationService ..> ActivityLog : creates
    PermissionPolicy ..> AccountProfile : checks role
```

> [!NOTE]
> **Composition (`*--`) vs. Aggregation (`o--`):** Filled diamonds (`*--`) represent `CASCADE` ownership where child objects cannot exist without their parent (`AccountProfile` → `User`, `BookingEquipment` → `Booking`, `Notification` → `User`/`Booking`, `ActivityLog` → `Booking`). Hollow diamond (`o--`) represents `PROTECT` categorization (`EquipmentCategory` → `Equipment`), where equipment records represent an independent catalog concept.

---

## 3. Entity Relationship Diagram (ERD — Physical Database Schema)

Physical MySQL 8+ schema matching Django's applied migrations (`0001`–`0005`). Standard framework tables (`django_migrations`, `django_session`, `django_content_type`, `auth_group`, `auth_permission`, `django_admin_log`) are omitted for clarity.

```mermaid
erDiagram
    auth_user {
        int id PK
        varchar_128 password
        datetime_6 last_login "NULL"
        bool is_superuser
        varchar_150 username UK
        varchar_150 first_name
        varchar_150 last_name
        varchar_254 email
        bool is_staff
        bool is_active
        datetime_6 date_joined
    }

    accounts_accountprofile {
        bigint id PK
        int user_id FK, UK "ON DELETE CASCADE"
        varchar_20 role "DEFAULT resident"
    }

    venues_venue {
        bigint id PK
        varchar_150 name UK
        int_unsigned capacity
        varchar_100 image "NULL"
        bool is_active "DEFAULT TRUE"
        datetime_6 created_at
        datetime_6 updated_at
    }

    equipment_equipmentcategory {
        bigint id PK
        varchar_100 name UK
    }

    equipment_equipment {
        bigint id PK
        bigint category_id FK "ON DELETE PROTECT"
        varchar_150 name UK
        varchar_100 image "NULL"
        int_unsigned total_quantity "DEFAULT 0"
        int_unsigned reserved_quantity "DEFAULT 0"
        int_unsigned in_use_quantity "DEFAULT 0"
        bool is_active "DEFAULT TRUE"
    }

    bookings_booking {
        bigint id PK
        int resident_id FK "ON DELETE PROTECT"
        bigint venue_id FK "ON DELETE PROTECT"
        varchar_200 event_name
        longtext purpose
        int_unsigned expected_attendees
        datetime_6 start_at
        datetime_6 end_at
        varchar_25 status "DEFAULT pending"
        longtext rejection_reason
        longtext cancellation_reason
        varchar_25 status_before_cancellation
        int cancellation_reviewed_by_id FK "NULL, PROTECT"
        datetime_6 cancellation_reviewed_at "NULL"
        datetime_6 created_at
        datetime_6 updated_at
    }

    bookings_bookingequipment {
        bigint id PK
        bigint booking_id FK, UK "ON DELETE CASCADE"
        bigint equipment_id FK, UK "ON DELETE PROTECT"
        int_unsigned quantity
        datetime_6 returned_at "NULL"
    }

    notifications_notification {
        bigint id PK
        int recipient_id FK "ON DELETE CASCADE"
        bigint booking_id FK "NULL, CASCADE"
        varchar_200 title
        longtext message
        bool is_read "DEFAULT FALSE"
        datetime_6 created_at
    }

    notifications_activitylog {
        bigint id PK
        int actor_id FK "NULL, SET NULL"
        bigint booking_id FK "NULL, CASCADE"
        bigint equipment_id FK "NULL, SET NULL"
        varchar_100 action
        varchar_20 scope "DEFAULT booking"
        longtext description
        datetime_6 created_at
    }

    auth_user ||--|| accounts_accountprofile : "has profile"
    auth_user ||--o{ bookings_booking : "submits (resident_id)"
    auth_user ||--o{ bookings_booking : "reviews (cancellation_reviewed_by_id)"
    venues_venue ||--o{ bookings_booking : "hosts"
    bookings_booking ||--o{ bookings_bookingequipment : "requests"
    equipment_equipmentcategory ||--o{ equipment_equipment : "categorizes"
    equipment_equipment ||--o{ bookings_bookingequipment : "allocated in"
    auth_user ||--o{ notifications_notification : "receives"
    bookings_booking ||--o{ notifications_notification : "triggers"
    auth_user ||--o{ notifications_activitylog : "acts as"
    bookings_booking ||--o{ notifications_activitylog : "tracks"
    equipment_equipment ||--o{ notifications_activitylog : "tracks"
```

> [!IMPORTANT]
> `bookings_bookingequipment` enforces **`UNIQUE KEY unique_booking_equipment (booking_id, equipment_id)`** to prevent duplicate equipment entries on the same booking. `returned_at` and `notifications_activitylog` were introduced in Django migrations `0002`–`0004` (newer than the baseline `database/schema.sql` script).

---

## 4. System Architecture Diagram (UML Package / Component / Deployment View, pp. 19, 21, 23)

Models hardware/execution nodes (`«device»`, `«executionEnvironment»`, `«node»`), logical Django packages (`«package»`), and component dependencies (`«component»`, `«artifact»`, `«service»`).

```mermaid
flowchart TB
    subgraph ClientNode["«device» Client Workstation / Browser"]
        UI["«component» Web UI (HTML5, CSS3, JavaScript)"]
    end

    subgraph AppNode["«executionEnvironment» Django 5.2 Application Server (WSGI / ASGI)"]
        direction TB
        Middleware["«component» Middleware Pipeline (Security, Session, Common, CSRF, Auth, Messages, XFrame)"]
        Router["«component» Root URL Router (project/urls.py)"]

        subgraph DomainPackages["«package» Domain Applications (MTV)"]
            direction LR
            PkgAccounts["«package» accounts"]
            PkgVenues["«package» venues"]
            PkgEquipment["«package» equipment"]
            PkgBookings["«package» bookings"]
            PkgNotif["«package» notifications"]
        end

        subgraph SharedComponents["«component» Shared Architectural Layers"]
            direction LR
            CompPerm["«component» RBAC Permissions (permissions.py)"]
            CompForms["«component» Forms & Formsets"]
            CompServices["«component» Services Facade (bookings / notifications)"]
            CompSignals["«component» Signal Receivers (Observer)"]
            CompTemplates["«component» Role Templates"]
            CompORM["«component» Django ORM & DB Cursor Adapter"]
        end
    end

    subgraph DBNode["«node» MySQL 8+ Database Server"]
        direction TB
        DBTables["«artifact» Relational Tables (9 Core + Auth/Session)"]
        DBProcs["«artifact» Stored Procedures (sp_reserve_booking_equipment + 5 lifecycle procs)"]
        DBViews["«artifact» Reporting Views (vw_booking_status_summary, vw_venue_utilization)"]
    end

    subgraph FileNode["«artifact» File Storage"]
        MediaStatic["Static & Media Files (src/public, src/media)"]
    end

    subgraph ExternalNode["«service» External Mail Service"]
        EmailSrv["Email Backend (django.core.mail)"]
    end

    UI -->|"HTTP/HTTPS + CSRF"| Middleware
    Middleware --> Router
    Router --> PkgAccounts
    Router --> PkgVenues
    Router --> PkgEquipment
    Router --> PkgBookings
    Router --> PkgNotif

    PkgAccounts -.-> CompPerm
    PkgVenues -.-> CompPerm
    PkgEquipment -.-> CompPerm
    PkgBookings -.-> CompPerm

    PkgAccounts -.-> CompForms
    PkgVenues -.-> CompForms
    PkgEquipment -.-> CompForms
    PkgBookings -.-> CompForms

    PkgBookings -.-> CompServices
    PkgEquipment -.-> CompServices
    PkgVenues -.-> CompServices
    PkgNotif -.-> CompServices

    PkgAccounts -.-> CompTemplates
    PkgVenues -.-> CompTemplates
    PkgEquipment -.-> CompTemplates
    PkgBookings -.-> CompTemplates
    PkgNotif -.-> CompTemplates

    CompTemplates -->|"Rendered HTML"| UI
    MediaStatic -->|"CSS, JS, Images"| UI

    PkgAccounts -.-> CompORM
    PkgVenues -.-> CompORM
    PkgEquipment -.-> CompORM
    PkgBookings -.-> CompORM
    PkgNotif -.-> CompORM
    CompServices -.-> CompORM

    CompORM -.->|"pre_save / post_save"| CompSignals
    CompSignals -.-> CompServices
    CompServices -->|"SMTP / fail_silently=True"| EmailSrv

    CompORM -->|"SQL / TCP 3306"| DBTables
    CompServices -->|"callproc()"| DBProcs
    DBProcs --> DBTables
    DBViews --> DBTables
```

> [!TIP]
> **Implementation accuracy:** All 6 stored procedures and 2 reporting views are installed via `database/*.sql` and migration `0005`. At runtime, `bookings/services.py` actively calls `sp_reserve_booking_equipment` from `mark_equipment_ready`, while booking creation, approval, rejection, and cancellation execute via Django ORM transactions (`transaction.atomic()` + `select_for_update()`).

---

## 5. Sequence Diagrams (Interaction View, pp. 35–36, 85–100)

Focused into two readable interaction diagrams following the slides: **left-to-right object ordering**, **lifelines with activation bars**, **hierarchical Dewey numbering (`1:`, `1.1:`, `1.1.1:`)**, **self-calls**, **`«create»` messages**, **return arrows**, and **`loop` / `alt` / `opt` combined fragments** with bracketed `[guard]` expressions.

### 5a. Submit Booking, Venue Review & Equipment Reservation

```mermaid
sequenceDiagram
    actor Resident as : Resident
    actor VenueAdmin as : VenueAdmin
    actor EquipAdmin as : EquipAdmin
    participant Form as form : BookingForm
    participant View as view : BookingView
    participant Service as svc : BookingService
    participant Signal as sig : BookingSignals
    participant NotifSvc as notif : NotificationService
    participant DB as db : MySQLDB

    Resident->>+View: 1: POST /bookings/new/ (bookingData, equipmentItems)
    View->>+Form: 1.1: is_valid()
    Form->>Form: 1.1.1: clean() [no duplicate equipment]
    Form-->>-View: 1.2: valid
    View->>View: 1.3: booking.full_clean() [future date, capacity, no conflicts]
    alt [validation passes]
        View->>+DB: 1.4: INSERT bookings_booking (status='pending')
        DB-->>-View: 1.5: booking_id
        loop [for each equipment item]
            View->>+DB: 1.6: INSERT bookings_bookingequipment
            DB-->>-View: 1.7: saved
        end
        DB-->>+Signal: 1.8: post_save(Booking, created=True)
        Signal->>+NotifSvc: 1.8.1: «create» notify(resident & VenueAdmins & Admins)
        NotifSvc->>DB: 1.8.2: INSERT notifications_notification
        NotifSvc-->>-Signal: 1.8.3: Notification
        Signal-->>-DB: 1.8.4: done
        View->>+NotifSvc: 1.9: «create» log_activity(resident, "Booking requested")
        NotifSvc->>DB: 1.9.1: INSERT notifications_activitylog
        NotifSvc-->>-View: 1.9.2: ActivityLog
        View-->>Resident: 1.10: redirect /bookings/mine/
    else [validation fails]
        View-->>Resident: 1.11: render booking_form.html (errors)
    end
    deactivate View

    VenueAdmin->>+View: 2: POST /bookings/venue/{pk}/{decision}/
    alt [decision == "approve" and has equipment]
        View->>+DB: 2.1: UPDATE status = 'equipment_review'
        DB-->>+Signal: 2.2: post_save(status changed)
        Signal->>+NotifSvc: 2.2.1: notify(resident & EquipmentAdmins & Admins)
        NotifSvc->>DB: 2.2.2: INSERT notifications_notification
        NotifSvc-->>-Signal: 2.2.3: done
        Signal-->>-DB: 2.2.4: done
        DB-->>-View: 2.3: updated
        View->>+NotifSvc: 2.4: log_activity(VenueAdmin, "Venue request approved")
        NotifSvc->>DB: 2.4.1: INSERT notifications_activitylog
        NotifSvc-->>-View: 2.4.2: done
        View-->>VenueAdmin: 2.5: redirect /bookings/venue/
    else [decision == "approve" and no equipment]
        View->>+DB: 2.6: UPDATE status = 'confirmed'
        DB-->>-View: 2.7: updated
        View->>NotifSvc: 2.8: log_activity(VenueAdmin, "Venue request approved")
        View-->>VenueAdmin: 2.9: redirect /bookings/venue/
    else [decision == "reject"]
        View->>+DB: 2.10: UPDATE status = 'venue_rejected', rejection_reason
        DB-->>-View: 2.11: updated
        View->>NotifSvc: 2.12: log_activity(VenueAdmin, "Venue request rejected")
        View-->>VenueAdmin: 2.13: redirect /bookings/venue/
    end
    deactivate View

    opt [status == 'equipment_review']
        EquipAdmin->>+View: 3: POST /bookings/equipment/{pk}/ready/
        View->>+Service: 3.1: reserve_booking_equipment(booking)
        Service->>+DB: 3.1.1: CALL sp_reserve_booking_equipment(booking.pk)
        Note right of DB: Locks booking and equipment rows inside transaction
        alt [sufficient stock available]
            DB-->>Service: 3.1.2: UPDATE reserved_quantity += qty and COMMIT
            Service-->>View: 3.2: reserved
            View->>+DB: 3.3: UPDATE status = 'equipment_ready'
            DB-->>+Signal: 3.4: post_save(status changed)
            Signal->>NotifSvc: 3.4.1: notify(resident)
            Signal-->>-DB: 3.4.2: done
            DB-->>-View: 3.5: updated
            View->>NotifSvc: 3.6: log_activity(EquipAdmin, "Equipment prepared")
            View-->>EquipAdmin: 3.7: success (marked ready)
        else [insufficient stock]
            DB-->>Service: 3.8: ROLLBACK & SIGNAL SQLSTATE '45000'
            Service-->>View: 3.9: raise ValidationError
            View-->>EquipAdmin: 3.10: display error message
        end
        deactivate DB
        deactivate Service
        deactivate View
    end
```

### 5b. Equipment Return & Cancellation Review

```mermaid
sequenceDiagram
    actor Resident as : Resident
    actor EquipAdmin as : EquipAdmin
    actor Admin as : Administrator
    participant View as view : Booking/EquipView
    participant Service as svc : BookingService
    participant NotifSvc as notif : NotificationService
    participant DB as db : MySQLDB

    opt [equipment allocated and event ended]
        EquipAdmin->>+View: 1: POST /equipment/allocations/{pk}/return/
        View->>+DB: 1.1: BEGIN atomic tx (select_for_update)
        View->>DB: 1.2: UPDATE reserved_quantity -= qty
        View->>DB: 1.3: UPDATE returned_at = now()
        DB-->>-View: 1.4: COMMIT
        View->>+NotifSvc: 1.5: «create» log_activity(EquipAdmin, "Equipment returned")
        NotifSvc->>DB: 1.5.1: INSERT notifications_activitylog
        NotifSvc-->>-View: 1.5.2: ActivityLog
        View-->>-EquipAdmin: 1.6: redirect /equipment/allocations/
    end

    opt [resident requests cancellation]
        Resident->>+View: 2: POST /bookings/{pk}/cancel/ (reason)
        View->>+DB: 2.1: UPDATE status_before_cancellation, status = 'cancellation_requested'
        DB-->>-View: 2.2: updated
        View->>+NotifSvc: 2.3: log_activity & notify_users(Admins)
        NotifSvc->>DB: 2.3.1: INSERT activitylog & notification
        NotifSvc-->>-View: 2.3.2: done
        View-->>-Resident: 2.4: redirect /bookings/mine/

        Admin->>+View: 3: POST /bookings/cancellations/{pk}/{decision}/
        alt [decision == "approve"]
            View->>+Service: 3.1: release_booking_equipment(booking)
            Service->>+DB: 3.1.1: atomic tx - decrement reserved_quantity (unreturned)
            DB-->>-Service: 3.1.2: COMMIT
            Service-->>-View: 3.2: released
            View->>+DB: 3.3: UPDATE status = 'cancelled', reviewer, reviewed_at
            DB-->>-View: 3.4: updated
            View->>NotifSvc: 3.5: log_activity(Admin, "Cancellation approved")
        else [decision == "reject"]
            View->>+DB: 3.6: UPDATE status = status_before_cancellation
            DB-->>-View: 3.7: updated
            View->>NotifSvc: 3.8: log_activity(Admin, "Cancellation declined")
        end
        View->>NotifSvc: 3.9: notify(resident via post_save signal)
        View-->>-Admin: 3.10: redirect /bookings/cancellations/
    end
```

---

## 6. Activity Diagram with Swimlanes (Behavioral Flow View, pp. 27–28, 101–107)

Incorporates **swimlanes** by actor/component, **initial/final nodes**, **`[guard]` expressions**, **merge diamonds**, **object-state notes** (`: Booking [Pending]`), and **fork/join** bars representing parallel audit logging and notification dispatch.

```mermaid
flowchart TD
    subgraph LaneResident["Swimlane: Resident"]
        Start(("Start")) --> HasAcc{"Active account?"}
        HasAcc -->|"[no]"| SignUp["Register Account (is_active=False)"]
        HasAcc -->|"[yes]"| Login["Log In"]
        Login --> Browse["Check Availability & Calendar"]
        Browse --> FillForm["Submit Booking Form & Optional Equipment"]
        FillForm --> WaitOutcome{"Request cancellation?"}
        WaitOutcome -->|"[yes, reason provided]"| ReqCancel["Submit Cancellation Request"]
        WaitOutcome -->|"[no]"| AttendEvent["Conduct Event"]
    end

    subgraph LaneSystem["Swimlane: System (Django / MySQL)"]
        Validate{"Valid form & model?"}
        ShowErr["Show Validation Errors"]
        SavePending["Save : Booking [Pending]"]
        Fork1[["FORK: Parallel Post-Save"]]
        LogAct1["Record ActivityLog"]
        SendNotif1["Send Notification & Email"]
        Join1[["JOIN"]]
        MergeNotify{"Merge Active Path"}
        SaveCancelled["Release Reserved Stock & Set : Booking [Cancelled]"]
        RestorePrev["Restore Previous Status"]
        ReserveSP["CALL sp_reserve_booking_equipment (row locks)"]
        StockOK{"Sufficient stock?"}
        RollbackErr["Rollback & Show ValidationError"]
        SetReady["Increment reserved_quantity & Set : Booking [Equipment Ready]"]
        SetConfirmed["Set : Booking [Confirmed]"]
        SetRejected["Set : Booking [Venue Rejected]"]
        RecordReturn["Decrement reserved_quantity & Set returned_at"]
        EndNode(("End"))
    end

    subgraph LaneVenue["Swimlane: Venue Admin"]
        ReviewVenue{"Review Venue Request"}
        HasEquip{"Equipment requested?"}
    end

    subgraph LaneEquip["Swimlane: Equipment Admin"]
        EquipQueue["Open Equipment Queue"]
        ReturnCheck{"Equipment allocated?"}
    end

    subgraph LaneAdmin["Swimlane: Administrator"]
        ActivateAcc["Activate Account"]
        ReviewCancel{"Review Cancellation"}
    end

    SignUp --> ActivateAcc
    ActivateAcc --> Login

    FillForm --> Validate
    Validate -->|"[invalid]"| ShowErr
    ShowErr --> FillForm
    Validate -->|"[valid]"| SavePending

    SavePending --> Fork1
    Fork1 --> LogAct1
    Fork1 --> SendNotif1
    LogAct1 --> Join1
    SendNotif1 --> Join1

    Join1 --> ReviewVenue
    ReviewVenue -->|"[reject, reason required]"| SetRejected
    SetRejected --> EndNode

    ReviewVenue -->|"[approve]"| HasEquip
    HasEquip -->|"[no]"| SetConfirmed
    HasEquip -->|"[yes]"| EquipQueue

    EquipQueue --> ReserveSP
    ReserveSP --> StockOK
    StockOK -->|"[insufficient stock]"| RollbackErr
    RollbackErr --> EquipQueue
    StockOK -->|"[available]"| SetReady

    SetConfirmed --> MergeNotify
    SetReady --> MergeNotify
    MergeNotify --> WaitOutcome

    ReqCancel --> ReviewCancel
    ReviewCancel -->|"[approve]"| SaveCancelled
    SaveCancelled --> EndNode
    ReviewCancel -->|"[decline]"| RestorePrev
    RestorePrev --> AttendEvent

    AttendEvent --> ReturnCheck
    ReturnCheck -->|"[yes]"| RecordReturn
    RecordReturn --> EndNode
    ReturnCheck -->|"[no]"| EndNode
```

---

## Traceability to Source Files

| Diagram | Primary Source Files |
|---|---|
| **Use Case Model** | [accounts/urls.py](file:///c:/16.%20Masteral%20-%20AY%202026-2027/Venuelution/src/accounts/urls.py), [bookings/urls.py](file:///c:/16.%20Masteral%20-%20AY%202026-2027/Venuelution/src/bookings/urls.py), [venues/views.py](file:///c:/16.%20Masteral%20-%20AY%202026-2027/Venuelution/src/venues/views.py), [equipment/views.py](file:///c:/16.%20Masteral%20-%20AY%202026-2027/Venuelution/src/equipment/views.py), [accounts/permissions.py](file:///c:/16.%20Masteral%20-%20AY%202026-2027/Venuelution/src/accounts/permissions.py) |
| **Class Diagram** | [accounts/models.py](file:///c:/16.%20Masteral%20-%20AY%202026-2027/Venuelution/src/accounts/models.py), [venues/models.py](file:///c:/16.%20Masteral%20-%20AY%202026-2027/Venuelution/src/venues/models.py), [equipment/models.py](file:///c:/16.%20Masteral%20-%20AY%202026-2027/Venuelution/src/equipment/models.py), [bookings/models.py](file:///c:/16.%20Masteral%20-%20AY%202026-2027/Venuelution/src/bookings/models.py), [notifications/models.py](file:///c:/16.%20Masteral%20-%20AY%202026-2027/Venuelution/src/notifications/models.py), [bookings/services.py](file:///c:/16.%20Masteral%20-%20AY%202026-2027/Venuelution/src/bookings/services.py), [notifications/services.py](file:///c:/16.%20Masteral%20-%20AY%202026-2027/Venuelution/src/notifications/services.py), [notifications/signals.py](file:///c:/16.%20Masteral%20-%20AY%202026-2027/Venuelution/src/notifications/signals.py) |
| **ERD** | [database/schema.sql](file:///c:/16.%20Masteral%20-%20AY%202026-2027/Venuelution/database/schema.sql), [bookings/migrations](file:///c:/16.%20Masteral%20-%20AY%202026-2027/Venuelution/src/bookings/migrations), [notifications/migrations](file:///c:/16.%20Masteral%20-%20AY%202026-2027/Venuelution/src/notifications/migrations) |
| **System Architecture** | [project/settings.py](file:///c:/16.%20Masteral%20-%20AY%202026-2027/Venuelution/src/project/settings.py), [project/urls.py](file:///c:/16.%20Masteral%20-%20AY%202026-2027/Venuelution/src/project/urls.py), [database/procedures.sql](file:///c:/16.%20Masteral%20-%20AY%202026-2027/Venuelution/database/procedures.sql), [database/views.sql](file:///c:/16.%20Masteral%20-%20AY%202026-2027/Venuelution/database/views.sql) |
| **Sequence Diagrams** | [bookings/views.py](file:///c:/16.%20Masteral%20-%20AY%202026-2027/Venuelution/src/bookings/views.py), [bookings/services.py](file:///c:/16.%20Masteral%20-%20AY%202026-2027/Venuelution/src/bookings/services.py), [equipment/views.py](file:///c:/16.%20Masteral%20-%20AY%202026-2027/Venuelution/src/equipment/views.py), [notifications/signals.py](file:///c:/16.%20Masteral%20-%20AY%202026-2027/Venuelution/src/notifications/signals.py) |
| **Activity Diagram** | [accounts/views.py](file:///c:/16.%20Masteral%20-%20AY%202026-2027/Venuelution/src/accounts/views.py), [bookings/views.py](file:///c:/16.%20Masteral%20-%20AY%202026-2027/Venuelution/src/bookings/views.py), [equipment/views.py](file:///c:/16.%20Masteral%20-%20AY%202026-2027/Venuelution/src/equipment/views.py), [database/procedures.sql](file:///c:/16.%20Masteral%20-%20AY%202026-2027/Venuelution/database/procedures.sql) |
