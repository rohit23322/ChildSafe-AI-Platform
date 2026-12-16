# 🛡️ ChildSafe AI
### AI-Powered Missing & Found Children Reporting Platform

<p align="center">
  **Building a safer community through technology and intelligent matching.**
</p>

---

## 📌 Overview

**ChildSafe AI** is an intelligent missing and found children reporting platform developed to support the reporting, searching, and identification of potential matches between missing and found child reports.

The platform combines a Python FastAPI backend, MySQL database, web-based frontend, and AI-assisted matching techniques to help users and administrators manage reports efficiently.

It also provides authentication, image management, real-time communication, and a human-reviewed verification workflow.

## 🎯 Key Features

| Feature | Description |
|---|---|
| 🔐 Secure Authentication | User registration, login, OAuth2 and JWT authentication |
| 👶 Child Reporting | Submit missing and found child reports |
| 🖼️ Image Management | Upload and retrieve child report images |
| 🤖 AI-Assisted Matching | Identify potential matches using similarity-based techniques |
| 🔎 Semantic Search | Search reports using semantic matching functionality |
| 📊 Admin Dashboard | Monitor reports, users, and platform statistics |
| 💬 Messaging System | Communication between administrators and reporters |
| ⚡ Real-Time Communication | WebSocket-based communication |
| ✅ Photo Review | Human review and verification of potential matches |
| 👤 User Profiles | Manage user profile information |

## 🧰 Technology Stack

**Backend**
- Python
- FastAPI
- SQLAlchemy

**Database**
- MySQL

**Frontend**
- HTML5
- CSS3
- JavaScript

**Authentication & Security**
- OAuth2
- JSON Web Tokens (JWT)

**AI & Intelligent Matching**
- Python-based similarity matching
- Semantic search

**Development Tools**
- Visual Studio Code
- Git & GitHub
- Postman
- Swagger / OpenAPI

## 🏗️ Project Architecture

The project follows a modular architecture that separates API routes, database models, validation schemas, and business services.

```text
ChildSafe-AI-Platform/
│
├── app/
│   ├── models/
│   │   ├── __init__.py
│   │   ├── child.py
│   │   ├── message.py
│   │   ├── photo_review.py
│   │   └── user.py
│   │
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── auth.py
│   │   ├── child.py
│   │   ├── dashboard.py
│   │   ├── image.py
│   │   ├── message.py
│   │   ├── photo_review.py
│   │   ├── profile.py
│   │   └── websocket.py
│   │
│   ├── schemas/
│   │   ├── __init__.py
│   │   ├── child_schema.py
│   │   ├── message.py
│   │   ├── photo_review_schema.py
│   │   └── user_schema.py
│   │
│   ├── services/
│   │   ├── ai_matching.py
│   │   └── semantic_search.py
│   │
│   ├── database.py
│   ├── dependencies.py
│   ├── main.py
│   ├── security.py
│   └── test_db.py
│
├── frontend/
│   ├── frontend/
│   │   └── image.png
│   ├── admin-children.css
│   ├── admin-children.html
│   ├── admin-children.js
│   ├── admin-users.html
│   ├── admin.html
│   ├── ai-matches.html
│   ├── child-details.html
│   ├── dashboard.html
│   ├── edit-child.html
│   ├── image.png
│   ├── index.html
│   ├── login.html
│   ├── my-reports.html
│   ├── photo-review-history.html
│   ├── photo-review.html
│   ├── profile.html
│   ├── register.html
│   ├── report.html
│   ├── script.js
│   ├── search.html
│   ├── style.css
│   └── user-messages.html
│
├── test_ai_matching.py
├── README.md
└── .gitignore
```

## ⚙️ Backend Modules

| Module | Responsibility |
|---|---|
| `main.py` | FastAPI application entry point |
| `database.py` | Database connectivity |
| `dependencies.py` | Reusable application dependencies |
| `security.py` | Authentication and JWT security |
| `models/` | Database models |
| `routes/` | REST API and WebSocket endpoints |
| `schemas/` | Data validation and serialization |
| `services/` | AI matching and semantic search |
| `test_db.py` | Database testing |

## 🤖 AI-Assisted Matching Workflow

1. A user submits a missing or found child report.
2. The application processes the available report information.
3. The matching service evaluates similarities between reports.
4. Potential matches are displayed for review.
5. An authorized human reviewer verifies the information.
6. Verification decisions are handled through the review workflow.

**Important:** AI-generated matches are suggestions, not confirmed identities. Human verification is essential.

## 🚀 Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/rohit23322/ChildSafe-AI-Platform.git
```

### 2. Open the project

```bash
cd ChildSafe-AI-Platform
```

### 3. Create a virtual environment

```bash
python -m venv venv
```

### 4. Activate the environment

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 5. Configure environment variables

Create a local `.env` file in the project root and configure the database connection and secret key using the variable names expected by the application.

Never upload this file to GitHub.

### 6. Install dependencies

Install the Python packages required by the application. Add a `requirements.txt` file to the repository to make dependency installation reproducible.

### 7. Run the FastAPI application

```bash
uvicorn app.main:app --reload
```

### 8. Open API documentation

```text
http://127.0.0.1:8000/docs
```

## 🔒 Security & Privacy

Child safety and privacy are central to this project.

- Do not publish real children's photographs or personal records.
- Keep database credentials and secret keys in environment variables.
- Exclude `.env` and private upload directories from Git.
- Restrict access to sensitive report information.
- Treat AI matching results as unverified suggestions.
- Require authorized human review before confirming a match.

## 🔮 Future Enhancements

- Advanced AI-powered image matching.
- Face recognition research with strict privacy and legal safeguards.
- Improved semantic search and matching accuracy.
- Notification system for potential matches.
- Enhanced analytics and reporting.
- Deployment with secure cloud infrastructure.

*Future enhancements are planned features and are not represented as currently implemented.*

## 👨‍💻 Developer

**Rohit Khomane**

Python Backend Developer | MCA Student

GitHub: [@rohit23322](https://github.com/rohit23322)

Project Repository: [ChildSafe AI Platform](https://github.com/rohit23322/ChildSafe-AI-Platform)

---

<p align="center">
  **ChildSafe AI — Technology for a Safer Tomorrow.** 🛡️
</p>
