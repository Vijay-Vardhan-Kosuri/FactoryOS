# FactoryOS — Enterprise Manufacturing ERP Platform

FactoryOS is a production-oriented, modular monolithic Enterprise Manufacturing Resource Planning (ERP) platform built with **Django 5 / Django REST Framework / Django Channels / Celery** on the backend and **React 18 / TypeScript / Vite / Tailwind CSS / TanStack Query / Recharts** on the frontend.

---

## Core Modules (20 Integrated Modules)

1. **Executive Dashboard** — Real-time production output, efficiency, machine utilization/downtime, quality rejection rate, low-stock alerts, inventory valuation, and audit activity with date/department/line filters.
2. **User & Employee Management** — Employee directory, departments, designations, shift preferences, activation/deactivation, and activity history.
3. **RBAC & Access Management** — 22 enterprise roles, centralized permission engine, department-scoped & object-level permissions, role-permission matrix, and assignment history.
4. **Supplier Management** — Vendor registration, verification workflow, material catalogs, performance evaluations, and restricted payment details.
5. **Procurement Management** — Purchase requisitions, multi-step approvals, supplier quotations, purchase orders, partial/full Goods Receipt Notes (GRN), and purchase returns.
6. **Raw Material Management** — SKUs, categories, UoMs, batch/lot traceability, shelf-life & expiry tracking, and wastage recording.
7. **Inventory Management** — Immutable transaction ledger, FEFO/FIFO material reservation with `select_for_update()` concurrency protection, stock adjustments, and valuation.
8. **Warehouse Management** — Multi-warehouse storage zones, racks, bins, inter-warehouse transfers, and activity logs.
9. **Production Planning** — Production lines, Bills of Materials (BOM), routing steps, capacity plans, and material availability checks.
10. **Production Order Management** — Full lifecycle (`DRAFT → APPROVED → SCHEDULED → MATERIALS_RESERVED → IN_PROGRESS → QUALITY_INSPECTION → COMPLETED → CLOSED`), material consumption, and progress logging.
11. **Machine & Equipment Management** — Machine registry, operating hours, utilization, downtime logs, and shop-floor breakdown reporting.
12. **Maintenance Management** — Preventive schedules, corrective/breakdown maintenance work orders, spare parts usage, costing, and verification approval.
13. **Quality Management & CAPA** — Inspection plans, incoming/in-process/finished-goods inspections, defect tracking, and Non-Conformance Reports (NCR/CAPA).
14. **Finished Goods Management** — Finished product catalog, batch association, packaging/labeling, and QC-gated dispatchable stock.
15. **Dispatch & Logistics Management** — Dispatch requests, QC-verified approvals, picking/packing lists, transporter & vehicle records, and delivery confirmation.
16. **Workforce & Shift Management** — Shift definitions, shift assignments, attendance, overtime, leave approvals, and shift handover reports.
17. **Manufacturing Cost Management** — Raw material, labor, machine, overhead, and wastage costing, unit cost, and planned vs. actual variance analysis.
18. **Notifications & Alerts** — In-app alerts, WebSocket channel support, unread tracking, and user preferences.
19. **Reports & Analytics** — 17 operational, inventory, quality, and financial reports with live preview, CSV export, and PDF export.
20. **Audit Logs & System Administration** — Immutable, SHA-256 checksum-verified audit logs and system settings.

---

## Local Host Quick Start (Dedicated Non-Conflicting Ports)

FactoryOS is configured to run on dedicated ports so it **does not disturb** default ports (`8000`, `5173`, `3000`, `3306`, `6379`):

- **Backend API**: `http://127.0.0.1:8120`
- **Frontend UI**: `http://127.0.0.1:5180`

### 1. Backend Setup (PowerShell)

```powershell
cd C:\Users\HP\.gemini\antigravity\scratch\FactoryOS\backend
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py seed_factoryos
.\.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8120
```

### 2. Frontend Setup (New PowerShell Terminal)

```powershell
cd C:\Users\HP\.gemini\antigravity\scratch\FactoryOS\frontend
npm.cmd run dev
```

Open **http://127.0.0.1:5180** in your browser.

### Development Seed Credentials

- **Super Admin**: `admin@factoryos.local` / `FactoryOS@Admin2026!`
- **Demo Role Accounts** (e.g., `production_manager@factoryos.local`, `procurement_manager@factoryos.local`, `qa_manager@factoryos.local`, `maintenance_manager@factoryos.local`, `dispatch_manager@factoryos.local`, `auditor@factoryos.local`): password `FactoryOS@Demo2026!`

> **Security Note**: Development seed credentials are strictly for local demonstration and must never be used in production.

---

## Docker Compose Deployment (MySQL 8 + Redis + Celery)

```bash
cp .env.example .env
docker compose up --build -d
```

Services expose MySQL on `3307`, Redis on `6380`, Backend on `8120`, and Frontend on `5180`.

---

## Running Tests

### Backend (Pytest — 90 test files)
```powershell
cd backend
.\.venv\Scripts\python.exe -m pytest --cov=apps --cov=config
```

### Frontend (Vitest — 35 test files)
```powershell
cd frontend
npm.cmd test
```

### End-to-End (Playwright — 15 spec files)
```powershell
cd frontend
npx.cmd playwright test
```

---

## Documentation Index

- [Architecture Guide](docs/ARCHITECTURE.md)
- [Database Schema](docs/DATABASE_SCHEMA.md)
- [RBAC & Permissions Guide](docs/RBAC_GUIDE.md)
- [API Reference](docs/API_REFERENCE.md)
- [Deployment, CI/CD & Testing Guide](docs/DEPLOYMENT_AND_TESTING.md)
