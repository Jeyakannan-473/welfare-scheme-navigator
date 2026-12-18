# Government Welfare Scheme Navigator

An academic web application that helps people explore welfare schemes, understand preliminary eligibility conditions, prepare required documents, and keep track of application-related updates.

**Live website:** [https://jeyakannan.pythonanywhere.com/](https://jeyakannan.pythonanywhere.com/)

> **Important:** This is an independent academic project, not an official government website. Eligibility results are preliminary guidance only. The demonstration scheme records must be checked against current official government sources before anyone relies on them.

---

## Overview

Finding the right government welfare scheme can be difficult when information is spread across multiple portals and eligibility rules and document requirements are not easy to understand. The Government Welfare Scheme Navigator brings these tasks together in one web application.

Users can browse schemes, enter profile details, review explainable rule-based eligibility assessments, check document readiness, save schemes, track application progress, and receive notifications. Administrators can manage scheme information and eligibility rules, review reports, and publish verified updates.

## Key features

### For users

- **Scheme discovery:** Browse and search welfare schemes by category and beneficiary group.
- **Quick eligibility check:** Try a preliminary assessment without creating an account.
- **Explainable eligibility assessment:** A rule-based IF–THEN expert system evaluates recorded conditions and returns one of three outcomes:
  - `Potentially Eligible`
  - `Not Eligible`
  - `Needs More Information`
- **Reason details:** Review which conditions matched, which did not, and which details are missing or unknown.
- **Scheme recommendations:** View relevance-based suggestions. Recommendation scores are not eligibility or approval probabilities.
- **Document readiness:** View scheme-specific document checklists, mark documents as available, and see readiness progress.
- **Document uploads:** Upload supported documents to the application.
- **Scheme comparison:** Compare up to three schemes.
- **Saved schemes and application tracker:** Bookmark schemes and maintain a self-reported application status.
- **Notifications:** Receive in-app notifications and manage notification preferences.
- **Bilingual assistant:** Ask scheme-related questions in English or Tamil.
- **Additional tools:** View scheme deadlines, print document checklists, and submit feedback about outdated information.

### For administrators

- Manage scheme records, categories, eligibility conditions, required documents, and source links.
- Review and verify scheme information before publishing it.
- Manage users and roles.
- Send notifications and review notification logs.
- Review user feedback about potentially outdated scheme information.
- Export scheme data as CSV.

## How the eligibility assessment works

The application uses a rule-based expert system rather than treating an AI prediction as an official decision.

1. A user enters profile information.
2. The system compares the available profile values with the scheme's configured conditions.
3. Each condition is evaluated using its configured operator and expected value.
4. The system produces an outcome and an explanation.

| Assessment result | Meaning |
|---|---|
| **Potentially Eligible** | No recorded condition is currently unmet. This is not an approval. |
| **Not Eligible** | At least one recorded condition is not satisfied. |
| **Needs More Information** | Required profile information or scheme conditions are missing or unknown. |

The recommendation module uses transparent relevance points to rank potentially relevant schemes. These points must not be interpreted as a chance of approval.

## Technology stack

| Area | Technologies |
|---|---|
| Backend | Python, Flask |
| Database and ORM | SQLAlchemy, Flask-SQLAlchemy |
| Database options | SQLite (default local setup), MySQL (optional) |
| Authentication | Flask-Login |
| Forms and CSRF protection | Flask-WTF |
| Rate limiting | Flask-Limiter |
| Frontend | HTML, CSS, JavaScript, Bootstrap 5 |
| Optional document text extraction | Tesseract OCR, pytesseract, Pillow |
| Testing | pytest |

The assistant works with the application's scheme records and assessment information. An optional OpenAI-compatible API endpoint can be configured to reword retrieved information; without that configuration, the built-in database-backed assistant is used.

---

## Run locally

### 1. Requirements

- Python 3.10 or later
- pip
- Git (optional, for cloning)
- MySQL only if you choose MySQL instead of the default SQLite database

### 2. Get the project

```bash
git clone <your-github-repository-url>
cd government-welfare-navigator
```

Alternatively, download this repository as a ZIP and extract it. Open a terminal in the project folder (the folder containing `run.py` and `requirements.txt`).

### 3. Create and activate a virtual environment

**Windows — Command Prompt**

```bat
python -m venv venv
venv\Scripts\activate
```

**Windows — PowerShell**

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**macOS / Linux**

```bash
python3 -m venv venv
source venv/bin/activate
```

### 4. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 5. Configure environment variables

Create your local `.env` file by copying `.env.example`.

**Windows — Command Prompt**

```bat
copy .env.example .env
```

**Windows — PowerShell / macOS / Linux**

```bash
cp .env.example .env
```

Open `.env` and set at least a long, private `SECRET_KEY`. To create an administrator during database seeding, also set `ADMIN_EMAIL` and `ADMIN_PASSWORD`. Use a strong password of at least 8 characters containing letters and numbers.

Do not commit `.env` or share your secrets. The repository includes `.env.example` as a configuration template.

### 6. Initialize the database and demonstration data

```bash
flask --app run.py seed
```

This command creates the database tables, inserts the demonstration scheme records that are not already present, and creates the administrator if valid admin credentials are configured in `.env`.

By default, the application uses a local SQLite database at `instance/welfare.db`. You do not need to install or configure MySQL for a basic local run.

### 7. Start the application

```bash
python run.py
```

Open [http://127.0.0.1:5000](http://127.0.0.1:5000) in your browser.

---

## Optional configuration

### MySQL

The project can use MySQL instead of SQLite.

1. Create a MySQL database and user.
2. Configure the connection string in `.env` using the following format:

```env
DATABASE_URL=mysql+pymysql://USERNAME:PASSWORD@localhost:3306/DATABASE_NAME?charset=utf8mb4
```

3. Run the seed command:

```bash
flask --app run.py seed
```

The repository includes `database_schema.sql` as a schema reference. Update any example credentials before using SQL scripts.

### Email notifications

Set the `MAIL_*` variables in `.env` to configure SMTP. In-app notifications do not require SMTP. SMTP acceptance does not guarantee that an email reaches the recipient's inbox.

### Optional LLM assistant

Set `LLM_API_URL`, `LLM_API_KEY`, and `LLM_MODEL` to configure a compatible chat-completions endpoint. Keep API keys private. If these values are not configured, the built-in assistant is used.

### Optional OCR

OCR is disabled by default. To enable it:

1. Install the Tesseract OCR application for your operating system.
2. Install the optional Python packages:

```bash
pip install pytesseract Pillow
```

3. Set `OCR_ENABLED=1` in `.env`.

OCR output is only a suggested document-type hint. Users must confirm it; it is not an automatic verification of a document.

---

## Demonstration scheme data

The project contains **19 demonstration scheme records** in its seed data. These records are provided for development and academic demonstration.

- Seeded records are marked as needing verification.
- Scheme conditions, benefits, deadlines, and document requirements may change.
- Some conditions are intentionally represented as unknown rather than guessed.
- An administrator should verify each record against the relevant official department or scheme portal before publishing it.

Do not use the demonstration data as a substitute for official eligibility confirmation or government advice.

## Tests

Run the test suite from the project root:

```bash
python -m pytest -q
```

The tests cover the expert-system evaluation logic and application workflows, including authentication, scheme operations, assessments, document readiness, notifications, administration, and safeguards.

## Project structure

```text
government-welfare-navigator/
├── app/
│   ├── ai/                 # Assistant, recommendations, optional OCR
│   ├── expert_system/      # Rule-based eligibility engine
│   ├── models/             # Database models
│   ├── notifications/      # Notification services
│   ├── routes/             # Public, user, admin, and assistant routes
│   ├── services/           # Assessment, scheme, document, and seed logic
│   ├── static/             # CSS, JavaScript, and images
│   ├── templates/          # Jinja templates for application pages
│   └── utils/              # Helpers, file handling, constants, and audit utilities
├── config/                 # Application configuration
├── instance/               # Local database location (generated)
├── migrations/             # Database migration files
├── scripts/                # Utility scripts
├── tests/                  # Automated tests
├── uploads/                # User-uploaded files (not committed)
├── .env.example            # Environment configuration template
├── .gitignore
├── database_schema.sql
├── requirements.txt
├── run.py
└── README.md
```

## Security and privacy notes

- Passwords are stored as hashes.
- Forms use CSRF protection.
- Administrative routes enforce role checks.
- Login, chat, and password-reset endpoints use rate limiting.
- Uploaded files are checked for allowed extensions and file signatures, assigned random names, and served through controlled routes.
- Secrets belong in environment variables, not source control.
- For HTTPS deployments, configure secure session cookies (`SESSION_COOKIE_SECURE=1`).

Before deploying a modified version, review its configuration, access controls, upload handling, and hosting environment.

## Project status and limitations

This is an academic project intended to demonstrate a welfare-scheme discovery and decision-support workflow. It does not submit applications to government departments, guarantee eligibility, or replace official verification. Always confirm current scheme details with the official source.

## Author

**Jeyakannan L**

---

**Live website:** [https://jeyakannan.pythonanywhere.com/](https://jeyakannan.pythonanywhere.com/)
