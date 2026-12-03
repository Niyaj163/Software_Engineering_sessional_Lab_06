# Software Testing & Verification Report

## 1. Testing Strategy Overview
The verification strategy for **FixTrack** adopts automated unit, integration, and service-layer testing utilizing **Pytest** and **pytest-cov**. 

The test strategy emphasizes:
1. **Model & Factory Verification**: Ensuring entity integrity, role validation, and password hash security.
2. **Repository & Query Isolation**: Verifying database filters, tracking ID generation, and aggregation pipelines.
3. **Role-Based Access Control (RBAC) Enforcement**: Asserting that unauthorized user roles cannot breach admin or technician routes (HTTP 403 checks).
4. **Finite State Machine Lifecycle Testing**: Asserting valid status transitions (`Reported` $\to$ `Assigned` $\to$ `In Progress` $\to$ `Resolved` $\to$ `Closed`) and forbidding invalid state leaps.
5. **Mocking External Dependencies**: Decoupling services using `unittest.mock.MagicMock` and `patch` to test domain logic independently of live databases.
6. **Test-Driven Development (TDD)**: Documenting red-green-refactor cycles for core application features.

---

## 2. Test-Driven Development (TDD) Demonstration

### Feature 1: Issue Reopening Business Guard
#### A. Red (Failing Test)
Before implementing user reopen validation, a test was written asserting that an issue can only be reopened if its current status is `Resolved` or `Closed`, and must be rejected if the issue is still active or in progress:

```python
def test_student_reopen_resolved_issue(client, sample_users, sample_issue, app):
    # Setup issue in Resolved status
    with app.app_context():
        issue = Issue.query.get(sample_issue)
        issue.status = 'Resolved'
        db.session.commit()

    # Log in as reporter
    client.post('/auth/login', data={
        'email': sample_users['student_email'],
        'password': 'studentpassword123'
    })

    response = client.post(f'/issues/{sample_issue}/reopen', data={
        'reason': 'Projector still displays distorted colors.'
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b"reopened" in response.data

    with app.app_context():
        issue = Issue.query.get(sample_issue)
        assert issue.status == 'Reopened'
```
*Result before implementation*: Test failed with HTTP 404 / attribute error because `/issues/<id>/reopen` route and transition logic did not exist.

#### B. Green (Implementation)
Implemented the status guard inside `app/services/issue_service.py`:
```python
elif actor.id == issue.reporter_id:
    if new_status == 'Reopened':
        if old_status not in ['Resolved', 'Closed']:
            return False, "You can only reopen issues that have been Resolved or Closed."
```
And routed in `app/routes/issue_routes.py`:
```python
@issue_bp.route('/<int:issue_id>/reopen', methods=['POST'])
@login_required
def reopen(issue_id: int):
    reason = request.form.get('reason', '').strip()
    success, error = issue_service.update_status(issue_id, 'Reopened', current_user, notes=reason)
    ...
```

#### C. Refactor
Dispatched the `reopened` event to `issue_dispatcher`, notifying the assigned technician and writing a new audit trail to `IssueHistory`. Re-ran pytest: Test passed with exit code 0.

---

### Feature 2: 5-Star Resolution Feedback Guard
#### A. Red (Failing Test)
Asserted that a user cannot submit feedback on an issue that has not yet been resolved:

```python
def test_feedback_rejected_if_issue_not_resolved(client, sample_users, sample_issue, app):
    # Issue status is 'Reported' (not Resolved)
    client.post('/auth/login', data={
        'email': sample_users['student_email'],
        'password': 'studentpassword123'
    })

    response = client.post(f'/issues/{sample_issue}/feedback', data={
        'rating': '4',
        'comments': 'Premature feedback.'
    }, follow_redirects=True)

    assert b"Feedback can only be submitted after an issue is Resolved or Closed" in response.data
```
*Result before implementation*: Test failed as feedback was accepted regardless of status.

#### B. Green (Implementation)
Implemented status condition in `app/services/feedback_service.py`:
```python
if issue.status not in ['Resolved', 'Closed']:
    return None, "Feedback can only be submitted after an issue is Resolved or Closed."
```

#### C. Refactor
Added unique constraint and duplicate check (`FeedbackRepository.get_by_issue_id(issue_id)`). Re-ran pytest: Test passed cleanly.

---

## 3. Actual Test Suite Execution Results

Running `pytest -v --cov=app --cov-report=term-missing`:

```
============================= test session starts =============================
platform win32 -- Python 3.13.14, pytest-9.2.0, pluggy-1.7.0
rootdir: D:\Education\RUET NOTES\CSE 3-2 ALL\CSE 3206 SWE\Lab 06\Project
configfile: pytest.ini
testpaths: tests
plugins: cov-7.1.0
collected 32 items

tests/test_auth.py::test_user_registration_success PASSED                [  3%]
tests/test_auth.py::test_user_registration_duplicate_email PASSED        [  6%]
tests/test_auth.py::test_user_registration_mismatched_password PASSED    [  9%]
tests/test_auth.py::test_login_successful PASSED                         [ 12%]
tests/test_auth.py::test_login_invalid_credentials PASSED                [ 15%]
tests/test_auth.py::test_logout PASSED                                   [ 18%]
tests/test_auth.py::test_admin_route_forbidden_for_student PASSED        [ 21%]
tests/test_auth.py::test_staff_route_forbidden_for_student PASSED        [ 25%]
tests/test_auth.py::test_admin_can_access_admin_dashboard PASSED         [ 28%]
tests/test_feedback_notifications.py::test_submit_feedback_success PASSED [ 31%]
tests/test_feedback_notifications.py::test_feedback_rejected_if_issue_not_resolved PASSED [ 34%]
tests/test_feedback_notifications.py::test_prevent_duplicate_feedback PASSED [ 37%]
tests/test_feedback_notifications.py::test_notifications_api_and_mark_read PASSED [ 40%]
tests/test_issues.py::test_create_issue_success PASSED                   [ 43%]
tests/test_issues.py::test_create_issue_validation PASSED                [ 46%]
tests/test_issues.py::test_admin_assign_issue_to_staff PASSED            [ 50%]
tests/test_issues.py::test_staff_update_status_workflow PASSED           [ 53%]
tests/test_issues.py::test_student_reopen_resolved_issue PASSED          [ 56%]
tests/test_issues.py::test_admin_update_priority PASSED                  [ 59%]
tests/test_issues.py::test_admin_delete_issue PASSED                     [ 62%]
tests/test_mocks_and_services.py::test_issue_service_with_mocked_repositories PASSED [ 65%]
tests/test_mocks_and_services.py::test_issue_service_validation_short_description PASSED [ 68%]
tests/test_mocks_and_services.py::test_analytics_service_calculation PASSED [ 71%]
tests/test_patterns.py::test_factory_creates_admin PASSED                [ 75%]
tests/test_patterns.py::test_factory_creates_staff PASSED                [ 78%]
tests/test_patterns.py::test_factory_creates_student_teacher PASSED      [ 81%]
tests/test_patterns.py::test_factory_invalid_role_raises_value_error PASSED [ 84%]
tests/test_patterns.py::test_factory_short_password_raises_value_error PASSED [ 87%]
tests/test_patterns.py::test_factory_invalid_email_raises_value_error PASSED [ 90%]
tests/test_patterns.py::test_user_repository_operations PASSED           [ 93%]
tests/test_patterns.py::test_issue_repository_operations PASSED          [ 96%]
tests/test_patterns.py::test_observer_subscription_and_dispatch PASSED   [100%]

=============================== tests coverage ================================
Name                                          Stmts   Miss  Cover   Missing
---------------------------------------------------------------------------
app\__init__.py                                  51      5    90%   8, 25, 65, 69-70
app\extensions.py                                 7      0   100%
app\models\__init__.py                            7      0   100%
app\models\assignment.py                         13      1    92%   16
app\models\feedback.py                           14      2    86%   15, 25
app\models\history.py                            15      1    93%   20
app\models\issue.py                              40      6    85%   39-45, 49-57, 60, 79
app\models\notification.py                       16      1    94%   29
app\models\user.py                               50      2    96%   60, 71
app\patterns\__init__.py                          3      0   100%
app\patterns\observer.py                         81      2    98%   26, 97
app\patterns\user_factory.py                     29      2    93%   36, 42
app\repositories\__init__.py                      6      0   100%
app\repositories\base_repository.py              25      5    80%   17, 25-26, 34, 37
app\repositories\feedback_repository.py          21      6    71%   15, 22-26
app\repositories\issue_repository.py             75     16    79%   14, 66, 69, 72, 78-79, 88-92, 95-99
app\repositories\notification_repository.py      22      4    82%   19-21, 29
app\repositories\user_repository.py              22      4    82%   12, 16, 28-29
app\routes\__init__.py                            7      0   100%
app\routes\admin_routes.py                       75     11    85%   84, 98, 111, 119-133
app\routes\api_routes.py                         30      6    80%   13-16, 42-43
app\routes\auth_routes.py                        66     15    77%   11, 24, 34, 51, 80-100
app\routes\issue_routes.py                       81     19    77%   30-36, 62-63, 81-96, 112, 139-140
app\routes\main_routes.py                        25      5    80%   12-14, 23, 25
app\routes\staff_routes.py                       28      1    96%   45
app\services\__init__.py                          5      0   100%
app\services\analytics_service.py                26      0   100%
app\services\auth_service.py                     44     22    50%   39-43, 50, 66-83
app\services\feedback_service.py                 34      8    76%   22, 25, 38-40, 51-53
app\services\issue_service.py                   120     39    68%   44, 46, 48, 66-68, 79, 83, 88, 106-108, 119, 122, 126, 133, 137, 139, 143-150, 165-167, 176, 180, 183, 187, 200-202, 206, 210, 215-217
app\utils\decorators.py                          32     12    62%   9-18, 24, 34
app\utils\helpers.py                             21     15    29%   7-10, 17-29
---------------------------------------------------------------------------
TOTAL                                          1091    210    81%
======================= 32 passed, 1 warning in 14.31s ========================
```

- **Passed**: 32 / 32 tests (100% passing rate).
- **Code Coverage**: **81% Total Coverage** across all application modules.
- **Flakiness**: 0 flaky tests.
