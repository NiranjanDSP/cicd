# Deployment & Rollback Guide

## Container Registry (GHCR)

Images are published to GitHub Container Registry using the repository owner's lowercase namespace:
- `ghcr.io/<username>/equippulse-backend:<git-sha>`
- `ghcr.io/<username>/equippulse-frontend:<git-sha>`

## GitHub Environments & Secrets

Configure the following in **GitHub Repository Settings -> Environments**:
1. **`staging`**: Automatic deployment after GHCR push.
2. **`production`**: Enable **Required reviewers** so production deployment pauses for manual approval.

Optional SSH deployment secrets (for deploying to a Linux Docker host):
- `STAGING_HOST`, `STAGING_USER`, `STAGING_SECRET_KEY`
- `PROD_HOST`, `PROD_USER`, `PROD_SECRET_KEY`
- SSH private key configured in workflow if deploying to a remote VM.

When `STAGING_HOST` / `PROD_HOST` are not set, the CD pipeline pulls the immutable SHA-tagged GHCR images in the GitHub runner, starts `docker-compose.deploy.yml`, and verifies `http://localhost:8000/health`.

## Rollback Procedure

1. Open **GitHub Actions -> EquipPulse CD -> Run workflow**.
2. Enter the previous known-good 40-character Git commit SHA in **`rollback_sha`**.
3. Click **Run workflow**.
4. The pipeline skips building new images, pulls the immutable `<rollback_sha>` images from GHCR, deploys to `staging`, awaits manual approval for `production`, and verifies `/health`.
