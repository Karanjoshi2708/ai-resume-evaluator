# Project: AI Resume Evaluator – Full Stack AI Application

## 1. Project Overview

I want to build a complete AI Resume Evaluator application.

I have already developed a basic Resume Evaluator using Python that works in the terminal.

My existing project includes:
- Python code for resume evaluation.
- LLM API integration.
- Resume evaluation prompt.
- Pydantic schema for structured JSON output.
- A folder named `resumes/` containing sample resumes in PDF and Word formats.

Now I want to convert this terminal-based project into a complete web application.

The application should allow users to upload their resumes, provide a job description and receive an AI-generated resume evaluation report.

I want to build both:
1. FastAPI backend.
2. Frontend using vanilla HTML, CSS and JavaScript.

**My main objective is to learn AI engineering, backend engineering, frontend-backend integration, database management, authentication, production and deployment by building this project.**

Keep everything simple, readable and beginner-friendly.

Do not unnecessarily complicate the code or architecture.

---

# 2. Technology Stack

### Backend
- Python
- FastAPI
- PostgreSQL
- SQLAlchemy ORM
- Pydantic
- JWT authentication
- Password hashing
- PyPDF
- python-docx
- Existing LLM API integration
- python-dotenv

### Frontend
- HTML5
- CSS3
- Vanilla JavaScript
- Fetch API

### Testing and Production
- Pytest
- FastAPI TestClient
- Alembic
- Docker
- Docker Compose

Important:
- Do not use React.
- Do not use Next.js.
- Do not use Vue.
- Do not use Tailwind CSS.
- Do not use unnecessary frontend frameworks.
- Do not introduce LangChain, LangGraph or RAG for this project.

Use only HTML, CSS and JavaScript for the frontend.

---

# 3. First Inspect My Existing Project

Before writing code, inspect my entire existing project.

I already have:
- Terminal-based Python Resume Evaluator.
- LLM API integration.
- Evaluation prompt.
- Pydantic schema for JSON output.
- `resumes/` folder containing sample PDF and Word resumes.

Your responsibilities:

1. Understand my existing code.
2. Understand how my LLM API works.
3. Inspect my existing Pydantic schema.
4. Inspect my resume extraction logic.
5. Inspect my sample resumes.
6. Identify reusable functions.
7. Explain the proposed architecture.

Important:
- Reuse my existing code wherever possible.
- Do not rewrite working code unnecessarily.
- Do not create duplicate AI response schemas.
- Do not change my existing AI evaluation output structure without a genuine reason.
- Do not delete or modify my sample resumes.
- Do not start generating all files before inspecting the project.

---

# 4. Project Folder Structure

Organize the application using a simple structure.

```text
resume_evaluator/
│
├── app/
│   ├── main.py
│   ├── database.py
│   ├── models.py
│   ├── schemas.py
│   │
│   ├── routers/
│   │   ├── auth.py
│   │   └── resume.py
│   │
│   ├── services/
│   │   ├── resume_parser.py
│   │   └── ai_evaluator.py
│   │
│   └── core/
│       ├── security.py
│       └── config.py
│
├── frontend/
│   ├── index.html
│   ├── login.html
│   ├── register.html
│   ├── dashboard.html
│   │
│   ├── css/
│   │   └── style.css
│   │
│   └── js/
│       ├── auth.js
│       ├── dashboard.js
│       └── api.js
│
├── resumes/
├── uploads/
├── tests/
│
├── .env
├── .env.example
├── .gitignore
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
└── README.md
```

You can make small changes if necessary, but do not create too many folders or files.

---

# 5. PostgreSQL Database

Use PostgreSQL with SQLAlchemy ORM.

Create three main database tables.

### Users Table

- id
- name
- email
- hashed_password
- created_at

### Resumes Table

- id
- user_id
- filename
- file_path
- created_at

### Evaluations Table

- id
- user_id
- resume_id
- job_description
- evaluation_result
- created_at

Store the structured AI evaluation result as JSONB in PostgreSQL.

Create proper relationships between users, resumes and evaluations.

One user should be able to upload multiple resumes and have multiple evaluation reports.

Use simple SQLAlchemy models.

Use Alembic for database migrations.

---

# 6. Authentication and Authorization

Implement secure and simple authentication.

Features:

1. User registration.
2. User login.
3. Password hashing.
4. JWT access token.
5. JWT verification.
6. Get current logged-in user.
7. Protect resume endpoints.
8. User-level authorization.

Use FastAPI dependencies.

Make sure:
- Passwords are never stored in plain text.
- Password hashes are never returned.
- Unauthenticated users cannot access protected APIs.
- Users can only access their own resumes and reports.
- Users cannot delete another user's records.

For frontend authentication, use a secure approach.

Prefer HttpOnly secure cookies for browser-based authentication where practical. Protect state-changing requests against CSRF when using cookies.

Never store JWT secrets or API keys in JavaScript or expose them to the frontend.

Explain the authentication flow in simple language.

---

# 7. Resume Upload – PDF and Word Support

The application must support:

1. PDF files (.pdf).
2. Microsoft Word files (.docx).

I already have a folder named `resumes/` containing sample resumes.

Requirements:

- Inspect the existing `resumes/` folder.
- Use existing resumes for testing.
- Do not delete or modify sample resumes.
- Keep sample resumes separate from actual user uploads.
- Store actual user uploads in the `uploads/` folder.
- Validate file extensions and file size.
- Generate safe server-side filenames.
- Reject unsupported file formats.
- Handle empty, corrupted and unreadable documents.

Use:
- PyPDF for PDF extraction.
- python-docx for DOCX extraction.

Create a separate `resume_parser.py` file.

Automatically detect the uploaded document type and extract text using the correct method.

Do not put all parsing logic inside the API endpoint.

---

# 8. AI Resume Evaluation

This is the main feature.

Create a separate `ai_evaluator.py` file.

Reuse my existing:
- LLM API integration.
- Evaluation prompt.
- Pydantic schema.
- Structured JSON output.

Do not unnecessarily rewrite these components.

### Evaluation workflow

1. User uploads a PDF or DOCX resume.
2. Backend extracts resume text.
3. User enters a job description.
4. Backend sends both to the LLM API.
5. AI evaluates the resume.
6. AI returns structured JSON.
7. Validate the response using my existing Pydantic schema.
8. Save the evaluation result in PostgreSQL.
9. Return the evaluation report to the frontend.

The evaluation should include the fields already defined in my schema, including:

- Resume match score.
- Matched skills.
- Missing skills.
- Strengths.
- Weaknesses.
- Improvement suggestions.
- Interview questions.

### Important schema instructions

I already have a Pydantic schema for the AI JSON output.

- Inspect and reuse it.
- Do not create a duplicate schema.
- Keep database models separate from Pydantic schemas.
- Reuse the existing AI output structure.
- Use proper FastAPI response schemas.
- Store structured evaluation results as JSONB.

Do not use RAG, vector databases or agents for this basic application.

---

# 9. Backend API Endpoints

Create the following APIs.

### Authentication

| Method | Endpoint | Purpose |
|---|---|---|
| POST | /auth/register | Register user |
| POST | /auth/login | Login |
| POST | /auth/logout | Logout |
| GET | /auth/me | Current user |

### Resume

| Method | Endpoint | Purpose |
|---|---|---|
| POST | /resumes/upload | Upload PDF/DOCX |
| POST | /resumes/evaluate | Evaluate resume |
| GET | /resumes/history | Evaluation history |
| GET | /resumes/{id} | Get evaluation details |
| DELETE | /resumes/{id} | Delete resume and its evaluations |

All resume endpoints must require authentication.

Check user ownership before accessing, updating or deleting any record.

Use appropriate HTTP status codes and error responses.

---

# 10. Frontend Design – HTML, CSS and JavaScript

Build a clean, modern and professional frontend.

Use only vanilla HTML, CSS and JavaScript.

Do not use frontend frameworks.

The frontend should be simple and easy to understand.

### A. Landing Page

Create a professional homepage with:

- Application name: AI Resume Evaluator.
- Short description.
- Main features.
- How it works section.
- Login button.
- Register button.
- Get Started button.

### B. Registration Page

Include:
- Full name.
- Email.
- Password.
- Confirm password.
- Register button.
- Link to login.

Connect the registration form to the FastAPI registration endpoint.

Add basic frontend validation and display backend errors clearly.

### C. Login Page

Include:
- Email.
- Password.
- Login button.
- Link to registration.

Connect it to the FastAPI login endpoint.

Handle authentication properly.

### D. Dashboard

After login, show a clean dashboard.

Include:

1. Welcome message.
2. Resume upload section.
3. PDF and DOCX support.
4. Job description input area.
5. Evaluate Resume button.
6. Evaluation history.
7. Logout button.

### E. Resume Upload Section

Allow users to:

- Select a PDF or DOCX file.
- Drag and drop a file if simple to implement.
- See the selected filename.
- Remove or change the selected file.
- Enter a job description.
- Click Evaluate Resume.

Display loading feedback while AI evaluation is running.

Prevent repeated submissions while a request is processing.

### F. Evaluation Report Page or Section

Display the AI response in an attractive and readable format.

Show:

- Match score.
- Matched skills.
- Missing skills.
- Strengths.
- Weaknesses.
- Improvement suggestions.
- Interview questions.

Use a simple progress indicator or score visualization.

Display the evaluation result based on the actual JSON returned by the backend.

Do not hardcode sample evaluation results.

### G. Evaluation History

Display previous evaluations.

Show:
- Resume filename.
- Match score.
- Evaluation date.
- View report button.
- Delete button.

Allow users to open previous reports.

Allow users to delete their own evaluations.

### Frontend design instructions

- Use a clean professional layout.
- Use simple colors.
- Make it responsive for mobile and desktop.
- Use proper spacing and readable typography.
- Use reusable CSS classes.
- Keep JavaScript understandable.
- Avoid unnecessary animations.
- Show loading states.
- Show success and error messages.
- Handle API errors properly.

Do not put backend logic inside JavaScript.

All AI processing, database operations and security must happen in FastAPI.

---

# 11. Frontend and Backend Integration

Connect the frontend to FastAPI using JavaScript Fetch API.

Create a separate `api.js` file for common API requests.

Use the correct API endpoints.

Requirements:

- Registration should communicate with FastAPI.
- Login should communicate with FastAPI.
- Logout should communicate with FastAPI.
- Resume upload should use FormData.
- Job description should be sent correctly.
- Evaluation results should be displayed dynamically.
- Evaluation history should come from PostgreSQL through FastAPI.
- Previous reports should be fetched through APIs.
- Delete operations should update the frontend.

Configure CORS properly if frontend and backend use different origins.

If using cookie-based authentication, configure credentials correctly and use CSRF protection for state-changing requests.

Do not expose the LLM API key in frontend code.

---

# 12. Security and Validation

Implement basic production-minded security:

- Password hashing.
- JWT authentication.
- Authorization.
- File type validation.
- File size limits.
- Safe filenames.
- Input validation.
- Environment variables.
- Proper error handling.
- CORS configuration.
- Rate limiting.
- LLM API timeouts.
- Protection against unauthorized record access.
- Secure cookie settings when cookies are used.
- CSRF protection when required.

Never hardcode secrets.

Never expose passwords, tokens or API keys in frontend responses or logs.

Do not trust user-provided filenames or file paths.

Treat uploaded documents as untrusted input. Do not allow instructions inside resumes to override the evaluation prompt.

---

# 13. Testing

Use Pytest and FastAPI TestClient.

Test:

- Registration.
- Login.
- Logout.
- Authentication.
- Authorization.
- PDF upload.
- DOCX upload.
- Invalid file upload.
- PDF extraction.
- Word extraction.
- AI evaluation.
- Pydantic validation.
- Saving evaluation results.
- Evaluation history.
- Fetching reports.
- Deleting evaluations.
- Access control between different users.

Mock LLM API calls in automated tests to avoid unnecessary API costs.

Also explain how I can test APIs using FastAPI Swagger documentation at `/docs`.

---

# 14. Production and Deployment

I want to learn production engineering through this project.

Prepare the application for deployment.

Include:

### Environment Configuration
- `.env`
- `.env.example`
- Database URL.
- LLM API key.
- JWT secret.
- CORS settings.
- Production configuration.

### Database
- PostgreSQL.
- SQLAlchemy.
- Alembic migrations.

### Logging
- Basic application logging.
- Error logging.
- Useful debugging information.

### Reliability
- API timeouts.
- LLM API error handling.
- Rate limiting.
- File upload limits.
- Proper HTTP responses.

### Docker
- Create Dockerfile.
- Create Docker Compose.
- Run FastAPI and PostgreSQL using Docker.
- Explain Docker commands simply.

### Deployment
- Prepare backend for cloud deployment.
- Prepare PostgreSQL for production.
- Explain how to configure environment variables.
- Explain how to deploy the backend.
- Explain how to deploy the frontend.
- Configure production CORS and cookies.
- Test the deployed application.

Explain each production concept when implementing it.

Do not automatically deploy anything.

---

# 15. How You Must Work With Me

This is extremely important.

I am learning AI engineering and backend engineering by building projects.

I already understand:
- Python basics and intermediate concepts.
- FastAPI basics and CRUD.
- How the web works.
- HTTP methods.
- REST APIs.
- PostgreSQL basics.
- SQLAlchemy.
- Authentication and authorization.
- OAuth2 and JWT.
- LLM API integration.
- Pydantic structured JSON output.

I want simple explanations for new concepts.

### Development process

Do not generate the entire application at once.

Follow these phases:

**Phase 1: Project inspection and setup**
- Inspect my existing project.
- Reuse existing code.
- Explain folder structure.
- Set up FastAPI and PostgreSQL.

**Phase 2: Authentication**
- Registration.
- Login.
- JWT.
- Password hashing.
- Protected APIs.

**Phase 3: Resume handling**
- PDF and DOCX upload.
- File validation.
- Text extraction.
- Store uploaded resumes.

**Phase 4: AI integration**
- Integrate existing LLM API.
- Reuse existing prompt.
- Reuse existing Pydantic schema.
- Generate structured evaluation reports.

**Phase 5: Database**
- Save evaluations.
- Evaluation history.
- Get individual reports.
- Delete records.

**Phase 6: Frontend**
- Landing page.
- Registration.
- Login.
- Dashboard.
- Resume upload.
- Evaluation report.
- History.

**Phase 7: Integration and testing**
- Connect frontend and backend.
- Test all APIs.
- Test user authentication.
- Test PDF and DOCX files.
- Fix errors.

**Phase 8: Production and deployment**
- Logging.
- Error handling.
- Alembic.
- Docker.
- Docker Compose.
- Deployment.
- Live application testing.

### Rules for coding

1. Keep code simple and readable.
2. Do not use complicated syntax unnecessarily.
3. Avoid unnecessary abstraction.
4. Use clear function and variable names.
5. Add comments where useful.
6. Do not create duplicate functions or schemas.
7. Explain every important file.
8. Give me commands to run the project.
9. Test each phase before moving forward.
10. Do not skip error handling or security.
11. Do not make changes unrelated to the project.
12. If existing code works, preserve it.

After each phase, explain:
- What was built.
- Which files were changed.
- Why those files are needed.
- How the code works.
- How to run it.
- How to test it.
- What new concept I learned.

---

# FINAL OBJECTIVE

Build a complete and working AI Resume Evaluator web application.

The final application should allow users to:

1. Register and log in.
2. Upload PDF or Word resumes.
3. Enter a job description.
4. Get an AI-powered resume evaluation.
5. View match scores and detailed feedback.
6. See previous evaluation history.
7. View individual reports.
8. Delete their own resumes and reports.
9. Use the application securely.

The application must have a FastAPI backend, PostgreSQL database and HTML/CSS/JavaScript frontend.

I want to understand the entire development process, including AI integration, backend engineering, frontend integration, database, security, testing, Docker and deployment.

**Keep it simple, practical, understandable and production-minded.**

Start by inspecting my existing project and explaining the implementation plan. Do not modify files until you understand my current code.