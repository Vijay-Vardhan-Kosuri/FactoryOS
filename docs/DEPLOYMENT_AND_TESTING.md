# Deployment, CI/CD & Testing Guide

## GitHub Actions CI/CD (`.github/workflows/`)
- `ci.yml`: Runs on pushes and PRs to `main`. Executes Ruff linting, Bandit security scan, Django system checks, Pytest with coverage (with MySQL 8 & Redis services), TypeScript check (`tsc -b`), Vitest suite, Vite production build, and dependency audits.
- `backend-tests.yml`, `frontend-tests.yml`, `security-scan.yml`: Targeted workflows.

## Test Architecture (140 Individual Test Files)
- **Backend Unit Tests**: 40 files (`backend/tests/unit/`)
- **Backend API Tests**: 30 files (`backend/tests/api/`)
- **Backend Integration Tests**: 20 files (`backend/tests/integration/`)
- **Frontend Component Tests**: 20 files (`frontend/src/tests/components/`)
- **Frontend Integration Tests**: 15 files (`frontend/src/tests/integration/`)
- **End-to-End Playwright Tests**: 15 files (`frontend/e2e/`)
