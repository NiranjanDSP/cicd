# Troubleshooting Guide (Windows 11)

## 1. `npm` PowerShell Execution Policy Error
If `npm --version` fails with `running scripts is disabled on this system`, use `npm.cmd` instead of `npm` in PowerShell:
```powershell
npm.cmd install
npm.cmd run dev
```

## 2. Docker Desktop Not Running or Linux Containers Disabled
- Ensure Docker Desktop is started and switched to **Linux containers**.
- Verify with:
  ```powershell
  docker info
  ```

## 3. Port 8000 or 8080 Already in Use
- Check which process is using the port:
  ```powershell
  Get-NetTCPConnection -LocalPort 8000,8080 -ErrorAction SilentlyContinue
  ```
- Stop conflicting services or run `.\stop.ps1`.

## 4. Resetting Demo Database
To wipe the SQLite Docker volume and re-seed fresh demonstration data:
```powershell
docker compose down -v
docker compose up -d --build
```
