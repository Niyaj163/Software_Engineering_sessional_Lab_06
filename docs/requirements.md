# FixTrack – Software Requirements Specification (SRS)

## 1. Project Overview & Scope
FixTrack is an enterprise-grade campus maintenance and facility issue tracking platform engineered for universities. It bridges communication gaps between campus inhabitants (students, lecturers, departmental officers) and physical plant / estate maintenance divisions. FixTrack replaces archaic paper-based complaint registers with transparent, real-time workflow automation, SLA auditing, and executive analytics.

---

## 2. User Roles & Personas
FixTrack recognizes three primary stakeholder roles:

1. **Student / Teacher (End User)**:
   - Identifies and reports physical hazards or equipment breakdowns across classrooms, labs, buildings, and halls.
   - Monitors live status transitions of their reported tickets.
   - Reopens issues if maintenance resolution is unsatisfactory.
   - Evaluates technician workmanship with 1–5 star ratings and reviews upon completion.

2. **Maintenance Staff (Field Technician)**:
   - Receives prioritized work tickets assigned by campus administrators.
   - Accesses technical specifications, location details, and photo evidence.
   - Updates task status (`In Progress`, `Resolved`) and logs detailed work/part replacement notes.

3. **Administrator (Facility Manager / Estate Officer)**:
   - Exercises supervisory governance over all campus infrastructure issues.
   - Filters and reviews incoming incident reports.
   - Delegates work orders to qualified technicians based on workload and trade specialty.
   - Overrides priorities and deletes malicious or duplicate entries.
   - Analyzes campus failure trends and resource metrics via dynamic data visualizations.

---

## 3. Functional Requirements (FR)

### Module 1: Authentication & User Management
- **FR-1.1**: The system shall support user registration with name, university email, secure password, role selection, department, and contact telephone.
- **FR-1.2**: Passwords shall be salted and hashed using cryptographic standards (`pbkdf2:sha256` or `scrypt` via Werkzeug). Plaintext passwords must never be stored.
- **FR-1.3**: The system shall implement Role-Based Access Control (RBAC). Unauthorized attempts to access Admin or Staff routes must return HTTP 403 Forbidden.
- **FR-1.4**: Users shall be able to update their profile name, department, phone number, and change their account password.
- **FR-1.5**: Default administrative and technician accounts shall be seeded on system boot for demonstration and grading.

### Module 2: Issue Reporting
- **FR-2.1**: Authenticated users shall be able to submit maintenance issues specifying:
  - Title (minimum 5 characters).
  - Detailed Description (minimum 10 characters).
  - Category: Electrical, Plumbing, Internet, Computer/Lab Equipment, Furniture, Classroom, Other.
  - Campus Building and exact Room/Location details.
  - Urgency/Priority: Low, Medium, High, Critical.
  - Optional photo attachment (PNG, JPG, JPEG, WEBP up to 16MB).
- **FR-2.2**: The system shall generate a sequential, human-readable Tracking ID format (e.g., `FIX-YYYY-XXXX`).
- **FR-2.3**: Users shall have access to their personal history of reported tickets with real-time status badges.

### Module 3: Issue Management & Assignment
- **FR-3.1**: Administrators shall view an interactive registry of all campus reports with filtering by Category, Priority, Status, Date Range, and full-text keyword search.
- **FR-3.2**: Administrators shall assign issues to registered maintenance staff members along with operational instructions.
- **FR-3.3**: Administrators shall modify ticket priority levels based on campus safety and schedule constraints.
- **FR-3.4**: Administrators shall delete duplicate, spam, or inappropriate reports with mandatory confirmation prompts.

### Module 4: Issue Tracking & Lifecycle Workflow
- **FR-4.1**: The system shall enforce a finite state machine status lifecycle:
  $$\text{Reported} \longrightarrow \text{Assigned} \longrightarrow \text{In Progress} \longrightarrow \text{Resolved} \longrightarrow \text{Closed}$$
- **FR-4.2**: If a user is dissatisfied with repairs, they shall be permitted to transition the status from `Resolved` or `Closed` to `Reopened`, supplying a mandatory explanatory reason.
- **FR-4.3**: Maintenance staff shall update assigned issues to `In Progress` when starting repairs and to `Resolved` upon completion, appending resolution notes.
- **FR-4.4**: The system shall maintain an immutable `IssueHistory` audit log capturing every status transition, the acting user, notes, and exact UTC timestamps.

### Module 5: Admin Dashboard & Analytics
- **FR-5.1**: The administrator dashboard shall display real-time KPI metrics: Total Reported Issues, Open/Pending Issues, In Progress, Resolved/Closed Issues, Active Staff Force, and Average Satisfaction Rating.
- **FR-5.2**: The dashboard shall render interactive Chart.js visualizations:
  - Issues Distribution by Category (Doughnut chart).
  - Issues Breakdown by Priority (Categorical bar chart).
  - Monthly Incident Volume Trend (Continuous line chart).

### Module 6: Feedback & Notification System
- **FR-6.1**: Upon issue resolution, the system shall prompt the original reporter to submit a 1 to 5 star rating along with qualitative review comments.
- **FR-6.2**: The system shall strictly prevent duplicate feedback submissions for the same ticket.
- **FR-6.3**: An in-app event-driven notification system shall notify:
  - Technicians upon new ticket assignment.
  - Issue reporters upon status transitions or staff assignment.
  - Technicians when a resolved issue is reopened by an unsatisfied user.
- **FR-6.4**: Users shall view unread notification counts, view recent notification dropdowns, and mark notifications as read.

---

## 4. Non-Functional Requirements (NFR)

- **NFR-1 (Usability & Aesthetics)**: The user interface shall emulate modern SaaS design systems (inspired by Lyft Business), utilizing clean white cards, soft periwinkle/lavender accents, circular avatar badges, high-contrast typography, and intuitive pill-shaped buttons.
- **NFR-2 (Performance)**: Page render and dashboard analytics generation shall execute in under 200ms on SQLite under standard university load.
- **NFR-3 (Reliability & Persistence)**: All entity states, historical logs, file associations, and relationships shall persist safely across application restarts in SQLite.
- **NFR-4 (Security)**: Forms shall guard against SQL injection via SQLAlchemy ORM parameter binding, sanitize uploaded filenames via secure random hex hashes, and protect endpoints with session authentication and RBAC decorators.
- **NFR-5 (Maintainability & Modularity)**: Application components shall adhere to clean architectural layering: Models, Repositories, Services, Patterns, and Routes.
