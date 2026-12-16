# ChildSafe AI – Missing & Found Children Platform

An AI-assisted platform designed to help report, search, and identify potential matches between missing and found children.

## Project Overview

ChildSafe AI provides a centralized platform where users can report missing or found children, search reports, and review potential matches using intelligent matching techniques.

## Key Features

- User registration and secure login
- JWT-based authentication
- Missing and found child reporting
- Child image upload
- AI-assisted potential match detection
- Admin dashboard and user management
- Reporter messaging system
- Photo review and verification workflow
- Real-time communication using WebSockets

## Technology Stack

**Backend:** Python, FastAPI

**Database:** MySQL

**Frontend:** HTML, CSS, JavaScript

**Authentication:** OAuth2, JWT

**AI / Matching:** Python, semantic search and similarity-based matching

**Tools:** Git, GitHub, VS Code, Postman

## Project Structure

```text
ChildSafe/
├── app/
│   ├── models/
│   ├── routes/
│   ├── schemas/
│   ├── services/
│   ├── database.py
│   ├── security.py
│   └── main.py
├── frontend/
├── test_ai_matching.py
├── .gitignore
└── README.md
```

## Installation

1. Clone the repository.
2. Create and activate a Python virtual environment.
3. Install project dependencies using `pip install -r requirements.txt` if the requirements file is provided.
4. Configure database credentials and `SECRET_KEY` in a local `.env` file.
5. Start the FastAPI application:

```bash
uvicorn app.main:app --reload
```

6. Open the API documentation at:

`http://127.0.0.1:8000/docs`

## Security & Privacy

- Never commit `.env` files or credentials.
- Do not upload real children's photographs or personal records.
- Potential matches require human verification.
- This project does not claim automated facial recognition.

## Project Purpose

To support child safety through accessible reporting, intelligent search, and human-reviewed potential matching.

**Developer:** Python Backend Developer

**Project:** ChildSafe AI