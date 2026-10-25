# 🎓 SchoolOS AI — Intelligent Academic Assessment Agent

<p align="center">
  <strong>From Assessment to Measurable Academic Progress</strong><br>
  An intelligent school platform connecting assessments, learning-gap analysis, targeted revision, and retesting.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Platform-Education-1D4ED8?style=for-the-badge" alt="Education">
  <img src="https://img.shields.io/badge/AI-Assisted-Learning-0F766E?style=for-the-badge" alt="AI-assisted learning">
  <img src="https://img.shields.io/badge/Frontend-Next.js%20%7C%20React-334155?style=for-the-badge" alt="Next.js and React">
  <img src="https://img.shields.io/badge/Backend-Python%20%7C%20FastAPI-15803D?style=for-the-badge" alt="Python and FastAPI">
</p>

<p align="center">
  <a href="https://schoolos-ai-0z1k.onrender.com/"><strong>🌐 Live Application</strong></a>
  &nbsp; • &nbsp;
  <a href="https://keyrun1227.github.io/SchoolOS-AI-Demo/"><strong>🎮 Interactive Demo</strong></a>
  &nbsp; • &nbsp;
  <a href="mailto:chitturidurgasatyasaikiran@gmail.com"><strong>📩 Contact for Source Access</strong></a>
</p>

---

## 🖼️ Product Preview

### SchoolOS AI — Main Interface

<p align="center">
  <a href="https://github.com/user-attachments/assets/0b2fd412-85b9-41b1-81b6-2207a80ba526">
    <img src="https://github.com/user-attachments/assets/0b2fd412-85b9-41b1-81b6-2207a80ba526" width="900" alt="SchoolOS AI main interface">
  </a>
</p>

### Role-Based Dashboards

<table>
  <tr>
    <td align="center" width="50%">
      <strong>Principal Dashboard</strong><br><br>
      <a href="https://github.com/user-attachments/assets/cbee72b4-4e68-4eff-ae27-57a2864e643e">
        <img src="https://github.com/user-attachments/assets/cbee72b4-4e68-4eff-ae27-57a2864e643e" width="420" alt="Principal dashboard">
      </a>
    </td>
    <td align="center" width="50%">
      <strong>Teacher Dashboard</strong><br><br>
      <a href="https://github.com/user-attachments/assets/eeb7e5bd-8513-4af0-a00f-0f42c24726a0">
        <img src="https://github.com/user-attachments/assets/eeb7e5bd-8513-4af0-a00f-0f42c24726a0" width="420" alt="Teacher dashboard">
      </a>
    </td>
  </tr>
  <tr>
    <td align="center" width="50%">
      <strong>Student Dashboard</strong><br><br>
      <a href="https://github.com/user-attachments/assets/97dd29cc-bdfa-48f7-b73e-262404af4f3e">
        <img src="https://github.com/user-attachments/assets/97dd29cc-bdfa-48f7-b73e-262404af4f3e" width="420" alt="Student dashboard">
      </a>
    </td>
    <td align="center" width="50%">
      <strong>Parent Dashboard</strong><br><br>
      <a href="https://github.com/user-attachments/assets/a21a9af7-3dab-4b5d-b533-80e24e23a99d">
        <img src="https://github.com/user-attachments/assets/a21a9af7-3dab-4b5d-b533-80e24e23a99d" width="420" alt="Parent dashboard">
      </a>
    </td>
  </tr>
</table>

---

## 🌟 About the Project

**SchoolOS AI** is an education technology project designed to help schools turn academic assessment results into actionable learning activities.

Instead of treating marks as the final outcome, the platform aims to connect assessment performance with topic-level learning needs, focused revision, follow-up assessments, and measurable progress.

The application brings together four school-community roles:

- **Principal:** Review academic performance and support school-level decisions.
- **Teacher:** Manage assessments, record marks, analyse results, and plan revision.
- **Student:** Review permitted academic results and assigned learning activities.
- **Parent:** Follow linked children's academic performance and available progress information.

SchoolOS AI also includes an interactive academy-style homepage, a guided Scout product assistant, and a learning mission experience.

## 🎯 The SchoolOS Learning Cycle

<p align="center">
  <strong>📝 Assess → 🔍 Analyse → 📚 Revise → 🧪 Retest → 📈 Measure</strong>
</p>

| Stage | Purpose |
|---|---|
| Assess | Create assessments and record student performance. |
| Analyse | Identify learning needs from available assessment evidence. |
| Revise | Plan targeted learning activities for identified gaps. |
| Retest | Evaluate learning using follow-up assessments. |
| Measure | Compare saved results to understand progress. |

## ✨ Key Features

### 📊 Assessment and Marks Management

- Assessment creation and question editing.
- Support for curriculum-topic mapping.
- Marks entry and assessment-specific Excel workbook workflows.
- Marks workbook upload, validation, preview, and confirmation.
- Validation of marks, attendance, student records, and question identifiers.

### 🧠 Learning Analysis and Revision

- Analysis of recorded assessment results.
- Topic-level revision planning where supported.
- Teacher review and approval of revision tasks.
- Follow-up assessment and progress workflows.
- Student-facing revision and progress views.

### 🤖 AI-Assisted Features

- AI-assisted question-paper generation where a compatible provider is configured.
- Local deterministic fallback templates for supported question-generation workflows.
- Scout, a guided product assistant with allowlisted navigation.
- Separate configuration for question-generation and Scout AI integrations.

**AI availability depends on provider configuration, credentials, model access, and network connectivity.** Fallback responses are not evidence of live AI-provider connectivity.

### 🏫 Role-Based Workspaces

- Principal workspace.
- Teacher workspace.
- Student workspace.
- Parent workspace.

Access to records must be enforced by backend authentication and authorization, not just by frontend navigation.

### 🎮 Interactive Academy Experience

- Cinematic academy-style public homepage.
- Scout guided-tour console.
- Interactive role-specific concept visualizations.
- Assessment-to-improvement learning workflow.
- Three-step learning puzzle with progress and feedback.
- Contact page with a visitor-side email draft workflow.

The public academy includes illustrative sample values and fictional scenarios. It should not be interpreted as a live view of actual school records. The visual environment uses CSS-based spatial composition rather than a verified Three.js/WebGL game engine.

### 📈 Public Demo Analytics

The application includes an anonymous browser-identifier-based visitor counter. It counts browser profiles rather than verified individual people. Its persistence depends on the backend database and deployment storage configuration.

---

## 🖥️ Technology Stack

| Layer | Technology |
|---|---|
| Frontend | Next.js, React, TypeScript |
| Backend | Python, FastAPI |
| Database | SQLite in the current backend configuration |
| Database reference resources | PostgreSQL schema and migration files |
| API | HTTP/REST |
| AI integrations | Configurable Gemini integrations |
| Testing | Pytest, frontend checks, browser automation scripts |
| Deployment | Render |
| Local development | Windows batch launchers and manual setup |

Refer to the current source configuration and implementation reports for exact versions and feature-specific details.

## 🏗️ Architecture Overview

```text
                   SchoolOS AI
                       |
              ┌────────┴────────┐
              |                 |
          Frontend           User Roles
       Next.js / React    Principal / Teacher
                          Student / Parent
              |                 |
              └────────┬────────┘
                       |
                   FastAPI
                  Backend API
                       |
          ┌────────────┼────────────┐
          |            |            |
     Assessments    Analysis    AI Services
          |            |            |
          └────────────┼────────────┘
                       |
                   SQLite DB
```

This is a conceptual architecture. Actual behavior depends on the implemented endpoints, configuration, and deployed version.

## 📂 Repository Structure

```text
SchoolOS-AI-Assessment-Agent/
├── backend/
│   ├── app/
│   │   └── main.py
│   ├── tests/
│   ├── scripts/
│   └── requirements.txt
├── frontend/
│   ├── app/
│   ├── public/
│   ├── tests/
│   └── package.json
├── database/
├── docs/
├── .env.example
├── CHECK-BEFORE-PUSH.bat
├── START-SCHOOLOS.bat
├── START-SCHOOLOS-LOCAL.bat
├── RUN-BACKEND.bat
├── RUN-FRONTEND.bat
├── RUN-LOCALLY.md
├── SCOUT-AGENT-SETUP.md
├── manifest.json
└── README.md
```

This is a representative structure; use the repository itself as the authoritative file inventory.

---

## 🚀 Getting Started

### Prerequisites

- Python 3.11 or later, compatible with the backend requirements.
- Node.js 20 or later, with npm.
- Git.
- Internet access for initial dependency installation.
- Optional Gemini API keys for provider-backed AI features.

### Option 1: Windows Quick Start

1. Obtain approved access to the private source repository.
2. Clone or download the complete project.
3. Extract it into a writable directory if using an archive.
4. Open the project root.
5. Double-click `START-SCHOOLOS.bat`.
6. Follow the launcher's setup prompts.
7. Open the frontend at:

   **http://localhost:3000**

The launcher is designed to prepare the local environment and start the frontend and backend in separate command windows. Keep both windows open while testing.

For local development with a separate isolated manual-test database, use `START-SCHOOLOS-LOCAL.bat`.

### Option 2: Manual Setup

#### 1. Clone the Repository

The repository is private. Request access first; once approved, run:

```bash
git clone https://github.com/Keyrun1227/SchoolOS-AI-Assessment-Agent.git
cd SchoolOS-AI-Assessment-Agent
```

#### 2. Set Up the Backend

Create a Python virtual environment:

```bash
python -m venv backend/.venv
```

Activate it on Windows:

```bat
backend\.venv\Scripts\activate
```

Activate it on macOS/Linux:

```bash
source backend/.venv/bin/activate
```

Install the backend requirements:

```bash
pip install -r backend/requirements.txt
```

Use the startup command and working directory documented in `RUN-LOCALLY.md` for the current version.

The backend health endpoint is expected at:

```text
http://127.0.0.1:8000/health
```

The API documentation may be available at:

```text
http://127.0.0.1:8000/docs
```

#### 3. Set Up the Frontend

Open a separate terminal:

```bash
cd frontend
npm install
```

Configure the frontend API base URL using the supported environment variable:

```env
NEXT_PUBLIC_API_BASE_URL=http://127.0.0.1:8000
```

Use the actual backend address and port for your local environment.

Start the frontend development server:

```bash
npm run dev
```

Open:

```text
http://localhost:3000
```

**Important:** These commands are a general setup guide. Follow the current launcher and project documentation if configuration or startup requirements differ.

---

## 🔑 AI Configuration

SchoolOS AI supports separate configuration for its question-generation and Scout AI integrations.

| Variable | Purpose |
|---|---|
| `GEMINI_API_KEY` | Question-paper generation |
| `GEMINI_MODEL` | Optional question-generation model setting |
| `SCOUT_GEMINI_API_KEY` | Separate API key for Scout |
| `SCOUT_GEMINI_MODEL` | Optional Scout model setting |
| `NEXT_PUBLIC_API_BASE_URL` | Frontend backend API address |
| `NEXT_PUBLIC_SCHOOLOS_CONTACT_EMAIL` | Contact email displayed by the frontend |
| `SCHOOL_OS_AUTH_SECRET` | Backend authentication secret |
| `SCHOOL_OS_DB_PATH` | Backend database file path |
| `CORS_ORIGINS` | Permitted frontend origins, according to backend configuration |

Configure backend secrets in the backend environment, and frontend public settings in the appropriate frontend environment.

**Security rules:**

- Never place API keys or authentication secrets in `NEXT_PUBLIC_*` variables.
- Never commit `.env` files or private credentials.
- Use a strong, stable authentication secret.
- Configure the backend CORS allowlist with the exact frontend origin.
- Do not point the application at an empty replacement database without a verified migration and backup plan.

Refer to `SCOUT-AGENT-SETUP.md`, `.env.example`, and `RUN-LOCALLY.md` for configuration details.

---

## 🧪 Testing and Verification

Run backend tests from the repository root:

```bash
python -m pytest -q backend/tests
```

Run frontend checks from the frontend directory:

```bash
cd frontend
npm ci
npm run typecheck
npm run build
```

On Windows, the project also provides:

```text
CHECK-BEFORE-PUSH.bat
```

The pre-push script is intended to run frontend checks, a production build, Python syntax checks, and Git whitespace checks.

### Verification Status

The repository's latest documented checkpoint reports:

- **52 backend tests passed** at that checkpoint.
- Python compilation and selected frontend TypeScript syntax checks passed.
- Some browser workflow checks passed in earlier documented checkpoints.
- The frontend dependency installation timed out in the documented environment.
- A successful Next.js production build and full browser regression run were not verified for that checkpoint.
- Live Gemini generation and photo-based OCR were not verified; photo-based OCR was documented as not implemented.

These results are historical checkpoint results, not a guarantee about the current branch. Rerun the checks after making changes and before releasing an update.

---

## 🔒 Security and Privacy

SchoolOS AI is an evolving project and must be verified before production use with real student information.

Before a production release, validate:

- Authentication, logout, and session expiry.
- Backend authorization for every protected endpoint.
- Parent access restricted to linked children.
- Student access restricted to permitted personal records.
- School-level data isolation.
- Assessment, marks, and retest data integrity.
- Download and export permissions.
- Database persistence, backup, and recovery.
- Protection of AI keys and authentication secrets.
- Deployment CORS configuration and environment variables.

The public demo and illustrative academy visualizations should remain separate from real school records.

**Do not use unverified deployments for real student data.**

---

## 🌐 Live Application and Public Demo

### Live Application

https://schoolos-ai-0z1k.onrender.com/

### Interactive Demo with Sample Data

https://keyrun1227.github.io/SchoolOS-AI-Demo/

The interactive demo is maintained separately from the private source repository. It is intended to showcase the product concept and sample-data experience.

The public demo may simulate or illustrate some behaviors. Verify individual features before treating them as production functionality.

---

## 🔐 Private Source Code Access

The source repository is private:

**Repository:** [SchoolOS-AI-Assessment-Agent](https://github.com/Keyrun1227/SchoolOS-AI-Assessment-Agent)

Access is available upon request and subject to approval.

For access requests, technical discussions, demonstrations, or collaboration enquiries, contact:

**[chitturidurgasatyasaikiran@gmail.com](mailto:chitturidurgasatyasaikiran@gmail.com)**

Please include:

- Your name.
- Your organization, if applicable.
- The purpose of your request.
- The type of access or collaboration you need.

Do not share passwords, API keys, private student data, or production database files in access requests.

---

## 🌱 Development Workflow

The repository includes scripts for local testing and feature-branch development.

Recommended workflow:

1. Preserve the current working version.
2. Create a feature branch rather than directly modifying `main`.
3. Make focused changes.
4. Run backend tests and frontend checks.
5. Review `git diff` and check for secrets.
6. Push the feature branch.
7. Open a pull request and review the changes.
8. Merge only after the required checks and deployment implications have been reviewed.
9. Verify the deployed application separately.

The `PUSH-FEATURE-BRANCH.bat` helper is intended to push the current feature branch after confirmation; it does not merge branches automatically.

A local change or feature-branch push does not, by itself, update the deployed application.

---

## 🗺️ Roadmap

Engineering priorities include:

- [ ] Complete frontend production-build verification.
- [ ] Run full browser regression and responsive-layout checks.
- [ ] Verify all four role workflows end to end.
- [ ] Validate assessment-to-retest data integrity.
- [ ] Verify school-level and parent-child data isolation.
- [ ] Validate protected reports and download permissions.
- [ ] Verify database backup and recovery.
- [ ] Confirm persistent storage for deployment analytics.
- [ ] Complete AI-provider integration checks.
- [ ] Improve accessibility and maintainability.

These are verification and development priorities, not claims that every item is already complete.

---

## 👨‍💻 Project Information

- **Project:** SchoolOS AI — Intelligent Academic Assessment Agent
- **Repository:** `SchoolOS-AI-Assessment-Agent`
- **GitHub owner:** [Keyrun1227](https://github.com/Keyrun1227)
- **Live application:** https://schoolos-ai-0z1k.onrender.com/
- **Public demo:** https://keyrun1227.github.io/SchoolOS-AI-Demo/
- **Source access:** Private; request approval by email
- **Contact:** [chitturidurgasatyasaikiran@gmail.com](mailto:chitturidurgasatyasaikiran@gmail.com)

---

<p align="center">
  <strong>🎓 SchoolOS AI</strong><br>
  <em>Assess better. Teach smarter. Help every learner progress.</em><br><br>
  Built to support better academic decisions and more focused learning.
</p>
