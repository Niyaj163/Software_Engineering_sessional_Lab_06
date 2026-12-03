# Software Process Model Justification: Incremental Process Model

## 1. Selected Process Model
The development of **FixTrack – Smart Campus Issue & Maintenance Management System** followed the **Incremental Process Model**.

In an Incremental Model, the overall software requirements are partitioned into multiple modular increments (deliverable builds). Each increment undergoes its own requirement specification, architectural design, coding, testing, and integration phases before delivering a functional, demonstrable subset of the overall platform.

---

## 2. Justification for Selection

### A. Strict University Sessional Deadlines
University Software Engineering sessionals require an operational, working MVP for defense and viva today. A traditional Waterfall model carries catastrophic risk: testing and operational demonstration occur only at the very end of the lifecycle. If database or authentication bugs emerge late, no demonstrable software is ready. In contrast, the Incremental Model guaranteed that Core Increment 1 (Authentication & RBAC) and Increment 2 (Issue Reporting) were fully functional and testable before building advanced analytics or feedback modules.

### B. Role-Based Modular Decomposition
FixTrack naturally divides into distinct user roles and operational workflows:
- **Increment 1**: Foundation & User Identity (UserFactory, Password Hashing, RBAC).
- **Increment 2**: Core Issue Reporting & Persistence (Issue schema, file uploads, student portal).
- **Increment 3**: Admin Supervisory & Staff Assignment (Assignment repository, filtering).
- **Increment 4**: State Machine Workflow & Auditing (Observer pattern, status transitions, timeline).
- **Increment 5**: Analytics & Feedback (Chart.js visualizations, 5-star ratings, notifications).

### C. Test-Driven Development (TDD) Alignment
The Incremental approach integrates seamlessly with modern Test-Driven Development. As each increment's repository or service was defined, pytest test suites and mocks were written to validate business rules and verify role access barriers immediately.

---

## 3. Incremental Stages in FixTrack

```
+-------------------------------------------------------------------------------+
| Increment 1: Architectural Foundation & Authentication                        |
| - SQLAlchemy Setup, User Model, UserFactory, Login/Register Routes, RBAC      |
+---------------------------------------+---------------------------------------+
                                        |
                                        v
+-------------------------------------------------------------------------------+
| Increment 2: Core Issue Reporting & Student Dashboard                         |
| - Issue Repository, Tracking ID Generator, Attachment Uploads, UI Views       |
+---------------------------------------+---------------------------------------+
                                        |
                                        v
+-------------------------------------------------------------------------------+
| Increment 3: Assignment & Administration Workflows                            |
| - IssueAssignment Entity, Admin Management Table, Multi-Criteria Filtering    |
+---------------------------------------+---------------------------------------+
                                        |
                                        v
+-------------------------------------------------------------------------------+
| Increment 4: Lifecycle Finite State Machine & Observer Pattern                |
| - Reported -> Assigned -> In Progress -> Resolved -> Closed / Reopened        |
| - IssueSubject, NotificationObserver, AuditLogObserver, History Timeline     |
+---------------------------------------+---------------------------------------+
                                        |
                                        v
+-------------------------------------------------------------------------------+
| Increment 5: Executive Analytics, In-App Notifications & 5-Star Feedback      |
| - Chart.js Visualizations, Notification Dropdowns, Rating Guards, CI/CD       |
+-------------------------------------------------------------------------------+
```

---

## 4. Comparison with Alternative Models

| Evaluation Criteria | Incremental Model (Selected) | Waterfall Model (Rejected) | Agile / Scrum (Hybrid Adopted) |
| :--- | :--- | :--- | :--- |
| **Early Working Software** | ✅ Working MVP delivered at end of each increment | ❌ Software runnable only after final phase | ✅ Delivered in quick sprints |
| **Risk of Total Failure** | 🟢 Minimal; core modules always functional | 🔴 High; integration happens at the very end | 🟢 Very Low |
| **Suitability for Fixed Specs** | 🟢 High; all CSE 3206 requirements known upfront | 🟡 Moderate; inflexible to adjustments | 🟡 Overhead of sprint ceremonies |
| **TDD Integration** | 🟢 Natural fit for incremental unit testing | ❌ Difficult; tests planned after coding | 🟢 Excellent |
| **Suitability for Solo/Small Team** | 🟢 Ideal balance of structure and agility | ❌ Excessive documentation overhead | 🟡 High ceremony overhead |

---

## 5. Summary
The Incremental Process Model provided the optimal engineering balance: providing disciplined architectural structure, mitigating deployment risks, enabling continuous verification via Pytest, and ensuring a fully working, polished MVP ready for laboratory defense.
