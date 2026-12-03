# FixTrack – Personal Learning Log & Lab Sessional Journal

*Course: CSE 3206 – Software Engineering Sessional*  
*Project: FixTrack – Smart Campus Issue & Maintenance Management System*  
*Student Name*: [Insert Your Full Name Here]  
*Roll Number*: [Insert Your RUET Roll Number Here]  
*Date of Submission*: November 2026  

---

## Entry 1: Problem Identification & Domain Modeling
- **Date**: [Insert Date, e.g., 2026-11-20]
- **Focus Area**: Requirements engineering, campus facility survey, and entity modeling.
- **What I Worked On**:
  - Analyzed common campus maintenance hurdles at our university (e.g. broken lab power supplies, projector failures in lecture halls, plumbing leaks).
  - Drafted the primary entities: `User`, `Issue`, `IssueAssignment`, `IssueHistory`, `Notification`, and `Feedback`.
- **Key Takeaways & Lessons Learned**:
  - [Write 2-3 sentences in your own words about why separating Issue Assignment and Issue History into their own entities prevents data duplication.]
- **Challenges Faced & How I Overcame Them**:
  - [Write your experience, e.g. Deciding whether teachers and students needed distinct tables or could share a single role with unified permissions.]

---

## Entry 2: Architectural Patterns (Factory & Repository)
- **Date**: [Insert Date]
- **Focus Area**: Applying Factory and Repository patterns in Python/Flask.
- **What I Worked On**:
  - Built `UserFactory` to construct role-validated `User` objects.
  - Implemented `UserRepository` and `IssueRepository` to separate domain operations from raw SQLAlchemy query logic.
- **Key Takeaways & Lessons Learned**:
  - [Write your experience on how Repository pattern made unit testing easier by allowing mock objects.]
- **Challenges Faced & How I Overcame Them**:
  - [Write your experience, e.g. Understanding how to wrap generic CRUD methods in BaseRepository.]

---

## Entry 3: Event-Driven Architecture (Observer Pattern)
- **Date**: [Insert Date]
- **Focus Area**: Behavioral Observer pattern for notifications and audit logging.
- **What I Worked On**:
  - Implemented `IssueSubject`, `NotificationObserver`, and `AuditLogObserver`.
  - Dispatched events on status changes and assignments.
- **Key Takeaways & Lessons Learned**:
  - [Write how decoupling notification logic keeps the IssueService clean and maintainable.]
- **Challenges Faced & How I Overcame Them**:
  - [Write your experience on ensuring observers don't crash the main transaction if an optional notification fails.]

---

## Entry 4: Verification, TDD, and Pytest Suite
- **Date**: [Insert Date]
- **Focus Area**: Test-Driven Development, coverage reporting, and mocking.
- **What I Worked On**:
  - Wrote 32 automated tests covering authentication, issue lifecycle, RBAC, and services.
  - Demonstrated TDD red-green-refactor cycles for issue reopening and 5-star feedback guards.
  - Reached 81% test coverage across the application.
- **Key Takeaways & Lessons Learned**:
  - [Write your reflections on how writing failing tests first clarified boundary conditions.]
- **Challenges Faced & How I Overcame Them**:
  - [Write your experience with configuring test SQLite in-memory databases and mocking external repositories.]

---

## Entry 5: Final Integration & Sessional Defense Preparation
- **Date**: [Insert Date]
- **Focus Area**: UI polish (Lyft Business modern aesthetic), GitHub Actions CI/CD, and viva prep.
- **What I Worked On**:
  - Designed responsive role-specific dashboards with Chart.js visualizations.
  - Tested one-click demo credentials for live evaluator demonstration.
- **Key Takeaways & Lessons Learned**:
  - [Summarize your readiness for the viva and key software engineering concepts mastered.]
