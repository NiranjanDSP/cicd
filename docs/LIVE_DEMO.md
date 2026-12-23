# EquipPulse 10-Minute Live Demonstration Script

## Part 1: Application Walkthrough (4 Minutes)
1. **Start Stack (if not already running):**
   ```powershell
   .\start.ps1
   ```
2. **Login (http://localhost:8080):**
   - Use quick-fill **Admin** (`admin@equippulse.demo` / `Admin@123`).
3. **Dashboard:**
   - Highlight 30 equipment assets across Chennai, Coimbatore, and Bengaluru, status distribution chart, site utilization chart, recent maintenance, and alerts.
4. **Equipment Fleet:**
   - Filter by Site (`Chennai`) and Status (`Needs Attention`).
5. **Health Monitoring & Simulated Telemetry:**
   - Click the Activity icon on any machine.
   - Click **Simulate Warning** or **Simulate Critical** to trigger rule-based threshold evaluation and generate a live alert.
6. **Maintenance & Alerts:**
   - Acknowledge/Resolve the newly created alert in **Alerts**.
   - Show overdue work orders and complete a work order in **Maintenance**.
7. **System Info & Swagger:**
   - Open **System Info** in the UI and **http://localhost:8000/docs** in a new tab.

---

## Part 2: CI/CD & Rollback Scenarios (6 Minutes)

### Scenario 1: Successful CI/CD
1. Update a default threshold in `backend/app/config.py` (e.g., `engine_temp_warning_c: float = 94.0`).
2. Commit and push to `main`:
   ```powershell
   git add backend/app/config.py
   git commit -m "chore: tune engine temperature warning threshold to 94C"
   git push origin main
   ```
3. Open **GitHub Actions** to show CI passing, CD building SHA-tagged GHCR images, deploying to `staging`, and pausing for manual approval on `production`.
4. Approve `production` deployment in GitHub Actions.

### Scenario 2: Controlled CI Failure
1. Create a feature branch and enable the controlled failure flag in `.github/workflows/ci.yml` (or set `EQUIPPULSE_DEMO_FAIL_TEST: "1"` in the pytest step):
   ```powershell
   git checkout -b feature/demo-ci-failure
   ```
2. Push the branch and open a PR to `main` — show GitHub Actions failing at Stage 7/8 and blocking merge/deployment.
3. Revert the change, push again, and show CI turning green.

### Scenario 3: Controlled Rollback
1. Open **GitHub Actions -> EquipPulse CD -> Run workflow**.
2. Paste the previous known-good commit SHA into `rollback_sha`.
3. Run the workflow, approve `production`, and verify `/health` and `System Info` reflect the restored SHA.
