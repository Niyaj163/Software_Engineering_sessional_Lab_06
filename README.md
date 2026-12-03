# FixTrack – Smart Campus Issue & Maintenance Management System

[![FixTrack CI](https://github.com/Niyaj163/Software_Engineering_sessional_Lab_06/actions/workflows/ci.yml/badge.svg)](https://github.com/Niyaj163/Software_Engineering_sessional_Lab_06/actions)
![Python Version](https://img.shields.io/badge/Python-3.11%20%7C%203.12%20%7C%203.13-blue)
![Coverage](https://img.shields.io/badge/Coverage-81%25-brightgreen)
![Tests](https://img.shields.io/badge/Tests-34%20Passed-success)
![Framework](https://img.shields.io/badge/Framework-Flask%203.1-black)
![Design System](https://img.shields.io/badge/Theme-Lyft%20Business%20SaaS-5033E6)

FixTrack is a smart campus facility issue reporting and maintenance management platform engineered for university environments (developed for **RUET CSE 3206 Software Engineering Sessional**).

It bridges communication between students/faculty and maintenance departments, replacing slow, paper-based incident books with transparent, real-time tracking, role-based workflows, in-app notifications, and executive analytics.

---

## 🎨 Theme & UI Architecture
FixTrack features a modern SaaS dashboard inspired by the **Lyft Business design system**:
- Soft tinted lavender/periwinkle hero headers (`#ECE9FC`, `#E8E7FA`).
- Clean white cards with generous rounded corners (`20px` to `24px`).
- Circular icon badge accents and pill-shaped action buttons (`border-radius: 50rem`).
- Navy blue headings (`#101132`) and sky blue accents (`#0284C7`).
- Dedicated, role-tailored dashboards for **Administrators**, **Maintenance Staff**, and **Students/Teachers**.

---

## 🚀 Key Functional Modules

1. **Authentication & User Management**:
   - Secure registration, login, and profile editing.
   - Password hashing via Werkzeug cryptographic primitives (`scrypt` / `pbkdf2`).
   - Role-Based Access Control (RBAC) protecting admin, staff, and student routes.
   - Pre-seeded demonstration accounts for rapid laboratory grading.

2. **Issue Reporting**:
   - Multi-category support: *Electrical, Plumbing, Internet, Computer/Lab Equipment, Furniture, Classroom, Other*.
   - Campus building, exact room details, and urgency priorities (*Low, Medium, High, Critical*).
   - Optional file attachment upload (PNG, JPG, JPEG, WEBP up to 16MB) with UUID-sanitized filenames.
   - Sequential, human-readable Tracking IDs (e.g. `FIX-2026-0001`).

3. **Issue Management & Delegation (Admin)**:
   - Full registry with multi-criteria filtering by category, priority, status, date range, and keyword search.
   - Assign maintenance personnel with task notes.
   - Override priorities and delete inappropriate reports with confirmation dialogs.

4. **Issue Lifecycle Tracking & History**:
   - Finite state machine: $\text{Reported} \to \text{Assigned} \to \text{In Progress} \to \text{Resolved} \to \text{Closed}$.
   - Reopen support: Dissatisfied users can reopen resolved issues with mandatory justification.
   - Tamper-evident, timestamped `IssueHistory` audit timeline for all transitions.

5. **Admin Dashboard & Analytics**:
   - Real-time KPI summary cards (Total, Pending, Assigned, In Progress, Resolved, Staff Force, Satisfaction Rating).
   - Interactive **Chart.js** visualizations:
     - Issues by Category (Doughnut chart)
     - Issues by Priority (Bar chart)
     - Monthly Incident Trends (Line chart)

6. **Feedback & In-App Notifications**:
   - 1–5 star rating and review submission for resolved tickets.
   - Duplicate feedback prevention.
   - Event-driven notifications on task assignment, status updates, and reopen events.

---

## 📐 Software Design Patterns (In Actual Code)

| Pattern | Type | Implementation Location | Purpose & Value |
| :--- | :--- | :--- | :--- |
| **Factory Pattern** | Creational | `app/patterns/user_factory.py` | Encapsulates role creation (`UserFactory.create_user`, `create_admin`, `create_staff`), parameter validation, and secure password hashing. |
| **Repository Pattern** | Structural | `app/repositories/` | Decouples business services from direct SQLAlchemy queries (`UserRepository`, `IssueRepository`, `FeedbackRepository`, `NotificationRepository`). Enables mock testing. |
| **Observer Pattern** | Behavioral | `app/patterns/observer.py` | Event-driven notification system (`IssueSubject`, `NotificationObserver`, `AuditLogObserver`). Dispatches in-app alerts and audit logs whenever issues change state. |

---

## 🔑 Demo Credentials (For Sessional Viva & Evaluation)

| Role | Email | Password | Access Capabilities |
| :--- | :--- | :--- | :--- |
| **Administrator** | `admin@fixtrack.edu` | `admin123` | Full system governance, assignment, analytics, priority override, deletion |
| **Maintenance Staff** | `staff@fixtrack.edu` | `staff123` | Assigned task queue, work notes, update to In Progress or Resolved |
| **Plumbing Staff** | `plumber@fixtrack.edu` | `staff123` | Plumbing maintenance queue |
| **IT/Network Staff** | `network@fixtrack.edu` | `staff123` | Campus internet and lab equipment queue |
| **Student** | `student@fixtrack.edu` | `student123` | Submit issues, track personal issues, reopen tickets, provide 5-star ratings |
| **Teacher** | `teacher@fixtrack.edu` | `teacher123` | Submit classroom/lab defects, track progress, review technicians |

*Tip: The login page includes convenient one-click demo login buttons for instant demonstration!*

---

## 🛠️ Technology Stack
- **Backend**: Python 3.11+ / Flask 3.1
- **Database & ORM**: SQLite & SQLAlchemy (Flask-SQLAlchemy 3.1)
- **Authentication**: Flask-Login 0.6 & Werkzeug
- **Frontend**: HTML5, CSS3, Bootstrap 5.3, Bootstrap Icons, Chart.js 4.4
- **Testing & Coverage**: Pytest 9.2 & pytest-cov 7.1
- **CI/CD**: GitHub Actions (`.github/workflows/ci.yml`)
- **UML Modeling**: PlantUML (`docs/uml-class-diagram.puml`)

---

## ⚡ Installation & Execution Guide

### 1. Prerequisites
- Python 3.11, 3.12, or 3.13 installed.

### 2. Clone or Enter Project Directory
```bash
cd "d:/Education/RUET NOTES/CSE 3-2 ALL/CSE 3206 SWE/Lab 06/Project"
```

### 3. Setup Virtual Environment & Install Dependencies
```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment (Windows PowerShell)
.\venv\Scripts\Activate.ps1

# Install requirements
pip install -r requirements.txt
```

### 4. Initialize Database & Seed Demonstration Data
```bash
python seed_data.py
```

### 5. Launch FixTrack Application
```bash
python run.py
```
Open your browser and navigate to: **`http://127.0.0.1:5000`**

---

## 🧪 Running the Test Suite & Generating Coverage

Run the comprehensive test suite with line-by-line coverage:

```bash
pytest -v --cov=app --cov-report=term-missing
```

### Actual Test Results:
- **34 tests collected & passing** (32 unit/integration + 2 Selenium E2E tests, 100% pass rate) via Pytest.
- **81% overall test coverage** across the entire application codebase.
- Covers unit tests, integration tests, mock repositories, Selenium browser E2E, and TDD demonstrations (see `docs/testing-report.md`).

---

## 📚 Documentation Index
All detailed engineering documentation is available in the `docs/` directory:
- [Requirements Specification (SRS)](file:///d:/Education/RUET%20NOTES/CSE%203-2%20ALL/CSE%203206%20SWE/Lab%2006/Project/docs/requirements.md)
- [Use Case Specifications](file:///d:/Education/RUET%20NOTES/CSE%203-2%20ALL/CSE%203206%20SWE/Lab%2006/Project/docs/use-cases.md)
- [Incremental Process Model Justification](file:///d:/Education/RUET%20NOTES/CSE%203-2%20ALL/CSE%203206%20SWE/Lab%2006/Project/docs/process-model.md)
- [Software Design Patterns Report](file:///d:/Education/RUET%20NOTES/CSE%203-2%20ALL/CSE%203206%20SWE/Lab%2006/Project/docs/design-patterns.md)
- [PlantUML Class Diagram](file:///d:/Education/RUET%20NOTES/CSE%203-2%20ALL/CSE%203206%20SWE/Lab%2006/Project/docs/uml-class-diagram.puml)
- [Testing & Coverage Report](file:///d:/Education/RUET%20NOTES/CSE%203-2%20ALL/CSE%203206%20SWE/Lab%2006/Project/docs/testing-report.md)
- [Git & GitHub Workflow Guide](file:///d:/Education/RUET%20NOTES/CSE%203-2%20ALL/CSE%203206%20SWE/Lab%2006/Project/docs/git-workflow.md)
- [Personal Learning Log Template](file:///d:/Education/RUET%20NOTES/CSE%203-2%20ALL/CSE%203206%20SWE/Lab%2006/Project/docs/learning-log-template.md)
- [Reflection Essay Outline (500–700 words)](file:///d:/Education/RUET%20NOTES/CSE%203-2%20ALL/CSE%203206%20SWE/Lab%2006/Project/docs/reflection-essay-outline.md)
