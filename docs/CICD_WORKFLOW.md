# CI/CD Workflows

EquipPulse uses two GitHub Actions workflows:
1. **CI Pipeline (`.github/workflows/ci.yml`)** — runs on pushes to `main` and `develop`, and on pull requests targeting `main` or `develop`.
2. **CD Pipeline (`.github/workflows/cd.yml`)** — runs on pushes to `main` and manual `workflow_dispatch` (including controlled rollback).

## Continuous Integration (CI)

```mermaid
flowchart LR
    A[Checkout] --> B[Setup Python 3.11 & Node 20]
    B --> C[Ruff & ESLint]
    C --> D[Pytest Unit & Integration]
    C --> E[Vitest & Vite Build]
    D --> F[pip-audit & Upload Reports]
    E --> F
    F --> G[Docker Build Validation]
    G --> H[Trivy CRITICAL Scan]
```

## Continuous Delivery & Deployment (CD)

```mermaid
flowchart LR
    A[Push to main] --> B[Build Backend & Frontend Images]
    B --> C[Tag with Immutable Git SHA]
    C --> D[Trivy Security Gate]
    D --> E[Push to GHCR]
    E --> F[Deploy to staging Environment]
    F --> G[Staging /health Verification]
    G --> H{Manual Approval: production}
    H --> I[Deploy Same SHA to production]
    I --> J[Production /health Verification]
```

## Branching Strategy

- `main`: Production-ready, protected branch.
- `develop`: Integration branch for tested features.
- `feature/*`: Individual feature or bugfix branches merged via Pull Request into `develop` or `main`.
