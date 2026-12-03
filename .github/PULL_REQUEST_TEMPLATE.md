## Pull Request Title
<!-- Example: feat(issue): add file upload validation and preview modal -->

### 1. Description of Changes
<!-- Provide a concise summary of what this PR introduces, fixes, or refactors. -->

### 2. Module / Area Affected
- [ ] Module 1: Authentication & User Management (Role-based access)
- [ ] Module 2: Issue Reporting & File Uploads
- [ ] Module 3: Issue Management & Staff Assignment (Admin)
- [ ] Module 4: Issue Tracking & Status Workflow (Timeline)
- [ ] Module 5: Admin Analytics & Chart.js Visualizations
- [ ] Module 6: In-App Notifications & 5-Star Feedback
- [ ] Design Patterns (Factory, Repository, Observer)
- [ ] Documentation / CI/CD

### 3. Design Pattern Adherence
<!-- Did you use UserFactory, a Repository method, or the IssueSubject observer? -->
- [ ] Uses existing Repository or Factory abstractions.
- [ ] Dispatches events through `issue_dispatcher` if altering issue lifecycle.

### 4. Testing & Verification
<!-- How did you test your changes? -->
- [ ] Added or updated unit tests in `tests/`.
- [ ] Ran `pytest --cov=app` locally with all tests passing.
- [ ] Verified manually across role dashboards (Admin, Staff, Student).

### 5. Screenshots / UI Proof (Optional)
<!-- Attach screenshots or GIF if UI was modified -->

### 6. Checklist Before Requesting Review
- [ ] Code follows project style guidelines.
- [ ] No hardcoded secrets or passwords committed.
- [ ] Database migrations / schema changes persist reliably.
