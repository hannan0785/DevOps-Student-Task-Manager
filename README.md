# Student Task Manager

A cloud-deployed task management web application developed as an individual **DevOps Semester Project**. The application allows students to create, view, complete, and delete tasks through a simple web interface.

The project demonstrates foundational DevOps practices, including version control, automated testing, containerization, CI/CD automation, cloud deployment, and serverless database integration.

---

## Project Overview

The Student Task Manager provides a simple way for students to organize their academic tasks and track their progress.

### Key Features

- Add new tasks with a title and description.
- View all saved tasks.
- Mark tasks as completed.
- Delete tasks.
- Store task information in a SQL database.
- Persist data across page refreshes.
- Run locally during development.
- Deploy the application to Cloudflare Workers.
- Automatically test and deploy changes using GitHub Actions.

---

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.12 | Main programming language |
| Flask | Web application framework |
| HTML5 | Frontend structure |
| CSS3 | Frontend styling |
| Jinja2 | Dynamic HTML templating |
| SQLite | Local development database |
| Cloudflare D1 | Production SQL database |
| Cloudflare Workers | Serverless application hosting |
| Python Workers | Running Python applications on Cloudflare Workers |
| Wrangler / Pywrangler | Cloudflare configuration and deployment |
| Docker | Application containerization and build validation |
| Git | Version control |
| GitHub | Source code hosting and collaboration |
| GitHub Actions | Automated CI/CD pipeline |
| uv | Python dependency and environment management |
| pytest | Automated testing |

---

## System Architecture

The application uses a serverless cloud architecture.

```text
                  USER
                    |
                    v
          Cloudflare Workers URL
                    |
                    v
          Cloudflare Workers
                    |
                    v
             Python Runtime
                    |
                    v
             worker.py
                    |
                    v
             Flask Application
                 app.py
                    |
           +--------+--------+
           |                 |
           v                 v
       HTML/Jinja2       Application Logic
           |                 |
           +--------+--------+
                    |
                    v
              Cloudflare D1
               SQL Database
```

### Architecture Explanation

1. The user opens the application's public Cloudflare URL.
2. Cloudflare Workers receives the HTTP request.
3. The Python Workers runtime executes the Python application.
4. `worker.py` connects the Flask application to the Workers runtime using a WSGI adapter.
5. Flask processes the request and communicates with the database when necessary.
6. Cloudflare D1 stores and retrieves task records.
7. The application returns the appropriate HTML response to the user.

For local development, the application can use SQLite instead of Cloudflare D1.

---

## Project Structure

```text
DevOps-Student-Task-Manager/
│
├── .github/
│   └── workflows/
│       └── ci-cd.yml
│
├── migrations/
│   └── 0001_create_tasks.sql
│
├── public/
│   └── static/
│       └── style.css
│
├── static/
│   └── style.css
│
├── templates/
│   └── index.html
│
├── tests/
│   └── test_app.py
│
├── app.py
├── worker.py
├── wrangler.jsonc
├── Dockerfile
├── .dockerignore
├── .gitignore
├── pyproject.toml
├── uv.lock
├── requirements-docker.txt
└── README.md
```

### Important Files

| File | Description |
|---|---|
| `app.py` | Main Flask application, routes, and database operations |
| `worker.py` | Connects the Flask application to Cloudflare Workers using WSGI |
| `wrangler.jsonc` | Cloudflare Workers configuration and D1 database binding |
| `Dockerfile` | Instructions for building the application's Docker image |
| `.dockerignore` | Excludes unnecessary files from the Docker build context |
| `.gitignore` | Prevents unnecessary files from being tracked by Git |
| `pyproject.toml` | Defines project metadata and Python dependencies |
| `uv.lock` | Locks dependency versions for reproducible environments |
| `requirements-docker.txt` | Python dependencies installed in the Docker image |
| `ci-cd.yml` | Defines the GitHub Actions CI/CD workflow |
| `0001_create_tasks.sql` | SQL migration that creates the tasks table |
| `index.html` | Main application interface |
| `style.css` | Application styling |
| `test_app.py` | Automated application tests |

---

## Database Design

The application uses SQLite for local development and Cloudflare D1 for cloud deployment.

Both databases use SQL and support the application's task-management requirements.

### Tasks Table

The database contains a `tasks` table with the following structure:

| Column | Data Type | Description |
|---|---|---|
| `id` | INTEGER | Unique task identifier |
| `title` | TEXT | Task title |
| `description` | TEXT | Task description |
| `status` | TEXT | Task status (pending/completed) |
| `created_at` | DATETIME | Task creation timestamp |

### SQL Table Creation

```sql
CREATE TABLE IF NOT EXISTS tasks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    description TEXT DEFAULT '',
    status TEXT NOT NULL DEFAULT 'pending',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
```

### Database Migration

The SQL migration is stored in:

```text
migrations/0001_create_tasks.sql
```

It creates the tasks table if it does not already exist.

---

## Local Development Setup

### Prerequisites

Install the following tools:

- Python 3.12
- Git
- uv
- Node.js
- Docker Desktop (for Docker operations)

### 1. Clone the Repository

```bash
git clone https://github.com/hannan0785/DevOps-Student-Task-Manager.git
```

### 2. Navigate to the Project

```bash
cd DevOps-Student-Task-Manager
```

### 3. Install Dependencies

```bash
uv sync --group dev
```

This creates the Python virtual environment and installs the project dependencies, including development tools.

### 4. Run the Application

```bash
uv run python app.py
```

Open the application in your browser:

```text
http://localhost:5001
```

The local application uses SQLite for database storage.

---

## Docker Setup

Docker is used to package the application and its dependencies into a container image.

This helps provide a consistent environment for building and running the application.

### Build the Docker Image

```bash
docker build -t student-task-manager .
```

### Run the Docker Container

```bash
docker run -p 5001:5001 student-task-manager
```

Open:

```text
http://localhost:5001
```

### Docker Components

- **Dockerfile:** Defines the image build instructions.
- **Docker Image:** Contains the application and required dependencies.
- **Docker Container:** A running instance of the image.
- **.dockerignore:** Prevents unnecessary files from entering the build context.

**Note:** Docker image building is part of the CI pipeline. The production application is deployed separately to Cloudflare Workers using Pywrangler; Cloudflare Workers does not run this Docker image.

---

## Cloudflare Deployment

The application is deployed using Cloudflare Workers and Cloudflare D1.

### Cloudflare Services Used

| Service | Purpose |
|---|---|
| Cloudflare Workers | Hosts and executes the application |
| Python Workers | Provides the Python runtime |
| Cloudflare D1 | Stores application task data |
| Wrangler | Manages Worker configuration and deployment |
| Static Assets | Serves the application's CSS files |

### D1 Database Configuration

The D1 database is configured in `wrangler.jsonc`.

The application uses the following binding:

```json
{
  "binding": "student_task_manager_db",
  "database_name": "student-task-manager-db"
}
```

The binding allows the Worker application to access the configured D1 database.

### Static Assets

The Cloudflare configuration includes:

```json
"assets": {
  "directory": "./public"
}
```

The `public` directory contains static files that Cloudflare serves to the frontend.

### Deploy to Cloudflare

```bash
uv run pywrangler deploy
```

This command deploys the application using the Cloudflare configuration.

**Live Application:**

https://devops-student-task-manager.hangman7772.workers.dev

---

## CI/CD Pipeline

The project uses GitHub Actions to automate testing, Docker image building, and cloud deployment.

Workflow file:

```text
.github/workflows/ci-cd.yml
```

### Pipeline Workflow

```text
        Developer
            |
            v
       Git Push to Main
            |
            v
       GitHub Actions
            |
            v
      Checkout Repository
            |
            v
       Setup Python 3.12
            |
            v
       Setup Node.js 22
            |
            v
         Setup uv
            |
            v
     Install Dependencies
            |
            v
       Run pytest Tests
            |
            v
      Build Docker Image
            |
            v
    Deploy to Cloudflare
            |
            v
       Live Application
```

### Pipeline Stages

1. **Checkout Code:** Retrieves the latest repository code.
2. **Setup Python:** Configures Python 3.12.
3. **Setup Node.js:** Configures Node.js for the Cloudflare tooling.
4. **Setup uv:** Installs the Python package manager.
5. **Install Dependencies:** Installs the project and development dependencies.
6. **Run Tests:** Executes automated tests using pytest.
7. **Build Docker Image:** Checks whether the application Docker image can be built successfully.
8. **Deploy:** Deploys the application to Cloudflare Workers when code is pushed to the `main` branch.

### Deployment Conditions

The workflow runs on:

- Pushes to the `main` branch.
- Pull requests targeting the `main` branch.

The deployment stage only executes when code is pushed directly to `main`.

### GitHub Secrets

The following repository secrets are required for Cloudflare deployment:

| Secret | Purpose |
|---|---|
| `CLOUDFLARE_API_TOKEN` | Authenticates deployment requests |
| `CLOUDFLARE_ACCOUNT_ID` | Identifies the Cloudflare account |

These credentials are stored securely in GitHub repository settings and accessed by the workflow through GitHub Actions secrets.

They are not hardcoded into the source code.

---

## Version Control and Git Workflow

Git and GitHub are used to manage the project's source code and development history.

The project uses feature branches for development and the `main` branch for the integrated application.

### Main Branch

```text
main
```

### Feature Branches

```text
feature/initial-website
feature/docker
feature/github-actions
feature/d1-integration
```

### Common Git Commands

Clone the repository:

```bash
git clone https://github.com/hannan0785/DevOps-Student-Task-Manager.git
```

Check the current branch:

```bash
git branch
```

Check file changes:

```bash
git status
```

Create a feature branch:

```bash
git checkout -b feature/new-feature
```

Stage changes:

```bash
git add .
```

Commit changes:

```bash
git commit -m "Add new feature"
```

Push the branch:

```bash
git push -u origin feature/new-feature
```

The changes can then be merged into `main` through a GitHub Pull Request.

---

## Testing

The project uses pytest for automated testing.

Run the test suite:

```bash
uv run python -m pytest -v
```

The tests help verify that application functionality behaves as expected.

Testing is also integrated into GitHub Actions so that changes are checked automatically before deployment.

---

## Why Cloudflare?

Cloudflare was selected because it provides multiple services needed by this project within one ecosystem.

### Reasons for Choosing Cloudflare

- Supports Python applications through Python Workers.
- Provides serverless application hosting.
- Offers D1 as a managed SQL database.
- Supports static asset hosting.
- Provides Wrangler and Pywrangler deployment tooling.
- Integrates with GitHub Actions.
- Offers a free starting tier suitable for a small academic project, subject to usage limits.

### Comparison with Other Platforms

| Platform | Main Strength | Consideration for This Project |
|---|---|---|
| Cloudflare | Workers, D1, static assets, serverless infrastructure | Selected for integrated Python and database services |
| Render | Simple deployment of traditional web applications | A good alternative for hosting Flask |
| Vercel | Frontend applications and serverless functions | Less direct fit for this existing Flask and D1 architecture |
| AWS | Extensive cloud infrastructure and services | More infrastructure configuration than this small project requires |

Other platforms could also host a task-management application. Cloudflare was selected because its services fit the project's architecture, budget, and deployment requirements.

---

## Future Improvements

Potential improvements include:

- User registration and authentication.
- Individual task lists for different students.
- Task deadlines and reminders.
- Task priority levels.
- Search and filtering.
- Improved automated CRUD testing.
- Better validation and error handling.
- More secure task-management HTTP methods.
- Responsive frontend improvements.
- Monitoring and logging.

---

## Learning Outcomes

This project demonstrates practical understanding of:

- Web application development using Python and Flask.
- Relational database integration.
- Local versus cloud database environments.
- Git and GitHub version control.
- Feature branches and pull requests.
- Docker image creation.
- Automated testing with pytest.
- CI/CD pipeline implementation.
- GitHub Actions workflows.
- Cloud deployment using Cloudflare Workers.
- Serverless architecture and managed databases.
- Secure handling of deployment credentials.

---

## Author

**Individual DevOps Semester Project**

GitHub Repository:

https://github.com/hannan0785/DevOps-Student-Task-Manager

Live Application:

https://devops-student-task-manager.hangman7772.workers.dev

---

## License

This project was developed for academic and educational purposes as part of a university DevOps semester project.
