# FixTrack – Git & GitHub Engineering Workflow

This guide documents the branching conventions, commit guidelines, and pull request procedures used in developing and maintaining FixTrack.

---

## 1. Branching Strategy (Git Flow / Feature-Branch Model)

```
        feature/auth-factory
       /                    \
main ------------------------*---*---* (Releases / Stable)
       \                        /
        feature/issue-lifecycle
```

- **`main`**: The production-ready branch. Must always pass automated CI tests.
- **`feature/<module-name>`**: Dedicated branch for developing a new feature or module.
- **`bugfix/<issue-description>`**: Dedicated branch for addressing an identified bug.
- **`docs/<topic>`**: Documentation and architectural specification updates.

### Feature Branch Naming Rules:
- `feature/auth-user-factory`
- `feature/issue-reporting-uploads`
- `feature/admin-issue-assignment`
- `feature/observer-notifications`
- `feature/analytics-charts`
- `feature/feedback-rating`

---

## 2. Commit Message Standards (Conventional Commits)
All commit messages must follow the standard format:

```
<type>(<scope>): <short imperative summary>

[optional detailed body]
```

### Commit Types:
- `feat`: A new user-facing or architectural feature.
- `fix`: A bug fix.
- `refactor`: Code restructuring without changing external behavior.
- `test`: Adding or correcting tests.
- `docs`: Documentation updates.
- `style`: Formatting, CSS, or UI polish.

### Examples:
- `feat(auth): implement UserFactory for role construction`
- `feat(issue): add file upload support with uuid sanitization`
- `fix(rbac): prevent student role from viewing admin dashboard`
- `test(services): add mock tests for issue assignment workflow`

---

## 3. Pull Request (PR) Workflow

1. **Create Branch Locally**:
   ```bash
   git checkout -b feature/issue-tracking-timeline
   ```

2. **Develop, Test, and Verify**:
   Always run test suite before committing:
   ```bash
   pytest -v --cov=app
   ```

3. **Stage and Commit**:
   ```bash
   git add .
   git commit -m "feat(timeline): implement tamper-evident issue history log"
   ```

4. **Push to Remote**:
   ```bash
   git push origin feature/issue-tracking-timeline
   ```

5. **Open Pull Request on GitHub**:
   - Fill out the `.github/PULL_REQUEST_TEMPLATE.md`.
   - Ensure the automated GitHub Actions CI workflow triggers and turns green.
   - Request review from a teammate or mentor.

6. **Merge via Squash & Merge**:
   - Ensures a clean, linear git commit history on `main`.

---

## 4. Instructions for Student Sessional Git Activities
For completing lab assessment marks related to Git operations:
1. Initialize repository: `git init`
2. Add remote: `git remote add origin https://github.com/<your-username>/fixtrack.git`
3. Commit initial build: `git commit -m "chore: initial commit of FixTrack campus maintenance MVP"`
4. Push to GitHub: `git push -u origin main`
5. Create a demonstration branch, make a small change, push it, and open a PR on GitHub to demonstrate branch management to your lab instructor!

---

## 5. Documented Merge Conflict & Resolution

- **Conflicting Branches:** `docs/update-test-metrics` vs. `main` (after merging `feature/selenium-e2e-tests` via PR #1).
- **Conflicting File:** `README.md` (lines 143–152, `### Actual Test Results:`).
- **Cause:** Both branches modified the same test summary lines concurrently—`feature/selenium-e2e-tests` updated the count from `32` to `34` tests (adding Selenium E2E), while `docs/update-test-metrics` added the Pytest and `docs/testing-report.md` reference.
- **Resolution:** Merged `main` into `docs/update-test-metrics`, manually combined both changes in `README.md` to preserve the `34 tests collected & passing` metric, Selenium E2E coverage note, and `docs/testing-report.md` reference, then staged (`git add README.md`) and committed the merge resolution.
