# Software Design Patterns Implementation Report

FixTrack incorporates three classic Gang of Four (GoF) design patterns implemented directly within the core Python application code. This document analyzes their architectural motivation, trade-offs, and implementation locations.

---

## Pattern 1: Factory Pattern (Creational)

### 1. What Problem It Solves
User instantiation in multi-role systems (Admin, Maintenance Staff, Student/Teacher) involves varying default parameters, role-specific attributes, validation rules (e.g. minimum password lengths, email structure), and department defaults. Instantiating `User` directly inside multiple web route handlers leads to code duplication, inconsistent validation, and scattered password hashing logic.

### 2. Why It Was Selected
The `UserFactory` centralizes role creation rules, enforces email and password constraints, normalizes role strings (e.g. mapping `student` and `teacher` to `student_teacher`), and guarantees that `set_password()` is executed before any user object reaches the persistence layer.

### 3. Alternative Rejected: Direct Instantiation & Constructor Overloading
- **Rejected Approach**: Calling `User(name=..., email=..., role=...)` directly in routes or adding complex branching logic inside `User.__init__`.
- **Reason for Rejection**: Directly instantiating in routes violates the **Single Responsibility Principle** and mixes presentation-layer HTTP request handling with domain-entity construction and validation.

### 4. Implementation Location in Code
- **File**: `app/patterns/user_factory.py`
- **Methods**:
  - `UserFactory.create_user(role, name, email, password, department, phone)`
  - `UserFactory.create_admin(...)`
  - `UserFactory.create_staff(...)`
  - `UserFactory.create_student_teacher(...)`
- **Tested in**: `tests/test_patterns.py` (`test_factory_creates_admin`, `test_factory_invalid_role_raises_value_error`, etc.)

---

## Pattern 2: Repository Pattern (Structural / Architectural)

### 1. What Problem It Solves
Without repositories, raw SQLAlchemy queries (`db.session.query()`, `.filter()`, `.order_by()`) become scattered across Flask view functions and services. When database queries change or when writing unit tests, developers are forced to mock low-level SQLAlchemy query chaining (`query.filter().join().all()`), making tests brittle and coupling business logic directly to ORM mechanics.

### 2. Why It Was Selected
The Repository Pattern mediates between the domain logic layer (`AuthService`, `IssueService`, `AnalyticsService`) and the data mapping layer (`SQLAlchemy`). It exposes a clean collection-like interface (`get_by_tracking_id`, `filter_issues`, `get_all_staff`, `count_by_status`) while encapsulating all raw database query mechanics inside dedicated repository classes.

### 3. Alternative Rejected: Active Record Pattern / Direct Route Queries
- **Rejected Approach**: Relying purely on Flask-SQLAlchemy's Active Record model queries (e.g., `Issue.query.filter_by(...).all()`) directly inside route functions.
- **Reason for Rejection**: Mixing raw queries directly into route functions violates separation of concerns, makes independent service unit testing nearly impossible without a live database, and duplicates complex multi-criteria filter queries.

### 4. Implementation Location in Code
- **Files**:
  - `app/repositories/base_repository.py`: Generic CRUD operations (`get_by_id`, `get_all`, `add`, `update`, `delete`).
  - `app/repositories/user_repository.py`: User retrieval, role queries, staff rosters.
  - `app/repositories/issue_repository.py`: Issue filtering, tracking ID generator, aggregate status/priority/category counts.
  - `app/repositories/feedback_repository.py`: 5-star rating aggregation, duplicate guards.
  - `app/repositories/notification_repository.py`: Unread counters, user notification feeds.
- **Tested in**: `tests/test_patterns.py`, `tests/test_mocks_and_services.py`

---

## Pattern 3: Observer Pattern (Behavioral)

### 1. What Problem It Solves
When a campus issue changes state (e.g. `Reported` $\to$ `Assigned`, or `In Progress` $\to$ `Resolved`, or `Resolved` $\to$ `Reopened`), multiple auxiliary side effects must occur simultaneously:
1. In-app notifications must be created for the affected parties (technicians or student reporters).
2. An immutable audit entry must be appended to the `IssueHistory` table with actor and timestamp.
3. If resolved, feedback prompts must be triggered.

Hardcoding all these side-effect tasks inside the `update_status()` or `assign_staff()` functions causes tight coupling, bloated code, and makes it difficult to add new listeners (e.g. Email/SMS notifications) in the future.

### 2. Why It Was Selected
The Observer Pattern decouples the **Subject** (`IssueSubject`) from its **Observers** (`NotificationObserver`, `AuditLogObserver`). When an issue state change occurs, the service simply publishes an event (`issue_dispatcher.notify(event_type, issue, ...)`). All attached observers react autonomously without the issue service needing to know their internal details.

### 3. Alternative Rejected: Monolithic Procedural Hooks
- **Rejected Approach**: Writing a giant sequential function inside `IssueService.update_status()` that manually created notifications and history entries.
- **Reason for Rejection**: Violates the **Open/Closed Principle**. Adding future notification channels (such as SMS or WebSocket push) would require modifying core issue status logic, risking regression bugs.

### 4. Implementation Location in Code
- **File**: `app/patterns/observer.py`
- **Classes**:
  - `IssueObserver` (Abstract Observer Interface)
  - `NotificationObserver` (Concrete Observer: Creates `Notification` records)
  - `AuditLogObserver` (Concrete Observer: Creates `IssueHistory` records)
  - `IssueSubject` (Publisher/Observable: Maintains observer registry & dispatches notifications)
  - `issue_dispatcher` (Global singleton subject instance)
- **Tested in**: `tests/test_patterns.py` (`test_observer_subscription_and_dispatch`), `tests/test_mocks_and_services.py`
