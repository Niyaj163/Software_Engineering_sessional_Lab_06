# FixTrack – Use Case Specifications

This document outlines key use case specifications governing FixTrack.

---

## Use Case 1: Report a Maintenance Issue (UC-01)
- **Primary Actor**: Student / Teacher
- **Preconditions**: User must be authenticated in the FixTrack portal.
- **Postconditions**: New `Issue` persisted in database with `Reported` status; Tracking ID generated; Observer notified; Initial `IssueHistory` record created.

### Main Success Scenario:
1. User navigates to `/issues/new` or clicks "Report Issue" from dashboard.
2. System presents issue reporting form with title, category dropdown, priority, building, location, description, and optional file upload.
3. User fills in details and optionally attaches a photo of the damaged facility.
4. User clicks "Submit Maintenance Report".
5. System validates inputs:
   - Title $\ge$ 5 characters.
   - Description $\ge$ 10 characters.
   - Valid building and location provided.
   - Image extension matches allowed formats (PNG, JPG, JPEG, WEBP).
6. System generates unique sequential Tracking ID (e.g. `FIX-2026-0004`).
7. System saves issue through `IssueRepository`.
8. `issue_dispatcher` triggers `AuditLogObserver` to record the creation event.
9. System redirects user to `/issues/<id>` showing success notification and live tracking view.

### Alternate Flows:
- **5a. Validation Error**: Missing mandatory fields or invalid image type. System renders form with descriptive warning alert; entered text is preserved.

---

## Use Case 2: Assign Maintenance Staff to Issue (UC-02)
- **Primary Actor**: Campus Administrator
- **Preconditions**: Administrator is authenticated; Issue exists with status `Reported` or `Reopened`.
- **Postconditions**: Active `IssueAssignment` created; Issue status updated to `Assigned`; Notification dispatched to technician and reporter.

### Main Success Scenario:
1. Administrator opens `/admin/issues` or clicks "Assign Staff" on the dashboard.
2. System displays a modal with a dropdown of all registered maintenance personnel.
3. Administrator selects a technician and optionally writes instructions in the assignment note.
4. Administrator clicks "Assign Technician".
5. `IssueService` marks any previously active assignment as `Reassigned`.
6. New `IssueAssignment` created with status `Active`.
7. Issue status transitions to `Assigned`.
8. `issue_dispatcher` notifies:
   - `NotificationObserver`: creates in-app notification for assigned technician and informs reporter.
   - `AuditLogObserver`: appends assignment action to `IssueHistory`.
9. Flash message confirms successful assignment.

---

## Use Case 3: Update Work Progress and Resolve Issue (UC-03)
- **Primary Actor**: Maintenance Staff
- **Preconditions**: Staff member is logged in and assigned to the target issue.
- **Postconditions**: Issue status updated to `In Progress` or `Resolved`; Resolution notes recorded; Notifications dispatched.

### Main Success Scenario:
1. Technician logs into Staff Portal (`/staff/dashboard`) and views assigned tasks queue.
2. Technician selects a task and clicks "Update Status".
3. Technician selects status (`In Progress` when work commences, or `Resolved` upon completion) and writes diagnostic/repair notes.
4. System validates that the logged-in user is indeed the assigned technician for that ticket.
5. System updates issue status and timestamps.
6. `NotificationObserver` generates in-app notification for the original reporter.
7. If marked `Resolved`, reporter receives prompt to provide a 1–5 star rating.
8. `AuditLogObserver` records the transition in `IssueHistory`.

### Alternate Flows:
- **4a. Unauthorized User**: A technician attempts to update another technician's ticket. System rejects operation with error message "You can only update status for tasks assigned to you."

---

## Use Case 4: Reopen Resolved Issue (UC-04)
- **Primary Actor**: Student / Teacher (Original Reporter)
- **Preconditions**: Issue status is `Resolved` or `Closed`.
- **Postconditions**: Issue status updated to `Reopened`; Assigned technician notified; Reopen event logged in history.

### Main Success Scenario:
1. User inspects physical repair and determines defect was not adequately fixed.
2. User opens `/issues/<id>` and clicks "Reopen Issue".
3. Modal appears prompting user for detailed reason why issue is reopened.
4. User submits reason.
5. `IssueService` verifies issue was previously `Resolved` or `Closed`.
6. Status transitions to `Reopened`.
7. Observer notifies assigned technician and logs audit trail.
8. Flash message informs user that maintenance division has been notified.

---

## Use Case 5: Submit Quality Feedback Rating (UC-05)
- **Primary Actor**: Student / Teacher
- **Preconditions**: Issue status is `Resolved` or `Closed`; No feedback previously submitted for this issue.
- **Postconditions**: `Feedback` record saved; Average campus satisfaction rating recalculated.

### Main Success Scenario:
1. User accesses resolved issue detail page.
2. System displays star rating widget (1 to 5 stars) and feedback comments textarea.
3. User selects star rating and submits optional comments.
4. `FeedbackService` validates rating range ($1 \le \text{rating} \le 5$) and checks for duplicate submission.
5. Feedback is persisted.
6. Detail page renders read-only star review badge.

---

## Use Case 6: Review System Analytics & Resource Workload (UC-06)
- **Primary Actor**: Campus Administrator
- **Preconditions**: Administrator is logged in.
- **Postconditions**: Chart.js graphs rendered; aggregate workload and resolution rates displayed.

### Main Success Scenario:
1. Administrator accesses `/admin/dashboard`.
2. Backend `AnalyticsService` queries repositories for status breakdowns, category distributions, and monthly trends.
3. System populates KPI cards (Total, Pending, In Progress, Resolved, Staff Count, Satisfaction).
4. Client-side Chart.js script requests `/api/analytics` and renders dynamic doughnut, bar, and line charts.
5. Administrator accesses `/admin/staff` to examine individual technician active workloads.
