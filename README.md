# Task Management API
### ESOF401 – Software Deployment & Maintenance

A RESTful Task Management API developed with **Python and FastAPI** as part of the ESOF401 final project, *From Code to Production: Package, Deploy and Observe a Small Application*.

The project demonstrates containerization, continuous integration, application monitoring and structured logging using Docker, GitHub Actions, Prometheus and Grafana.

**GitHub Repository:**  
https://github.com/omerarsln427/task-management-api

---

## 1. Project Overview

The Task Management API provides basic task management functionality through HTTP endpoints. Users can create, retrieve, update and delete tasks.

The application is built with FastAPI and includes health monitoring, request instrumentation and structured JSON logging.

### Main Features

- Create, list, retrieve, update and delete tasks.
- Interactive API documentation with Swagger UI.
- Health check endpoint.
- Prometheus-compatible application metrics.
- Structured JSON request logs.
- Docker-based application packaging.
- Automated testing with pytest.
- GitHub Actions CI workflow.
- Grafana monitoring dashboard.

**Data storage note:** Task records are currently stored in application memory. Data is therefore not guaranteed to survive an API container restart.

---

## 2. Technologies Used

| Technology | Purpose |
|---|---|
| Python 3.12 | Programming language |
| FastAPI | REST API framework |
| Pydantic | Request and response validation |
| Docker | Application containerization |
| Docker Compose | Local service orchestration |
| GitHub Actions | Continuous integration |
| pytest | Automated testing |
| Prometheus | Metrics collection |
| Grafana | Metrics visualization |

Prometheus and Grafana are used together for the monitoring phase.

---

## 3. System Architecture

The application uses the following architecture:

```mermaid
flowchart LR
    Developer[Developer] -->|Git push / Pull Request| GitHub[GitHub Repository]
    GitHub --> Actions[GitHub Actions]
    Actions -->|Run tests| Tests[pytest]
    Tests -->|Success| DockerBuild[Docker Image Build]

    Client[API Client] -->|HTTP :8000| API[FastAPI Application]

    API -->|JSON logs| DockerLogs[Docker Logs]
    Prometheus[Prometheus :9090] -->|Scrape /metrics| API
    Grafana[Grafana :3000] -->|PromQL queries| Prometheus
```

### Data Flow

1. Developers push code changes to the GitHub repository.
2. GitHub Actions checks out the repository and runs automated tests.
3. After successful tests, the Docker image is built.
4. API clients send HTTP requests to the FastAPI application.
5. The application generates structured JSON logs.
6. Prometheus periodically collects metrics from the `/metrics` endpoint.
7. Grafana queries Prometheus and displays monitoring information.

---

## 4. API Endpoints

The application provides the following endpoints:

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Checks application health |
| GET | `/metrics` | Exposes Prometheus metrics |
| POST | `/tasks` | Creates a new task |
| GET | `/tasks` | Lists all tasks |
| GET | `/tasks/{task_id}` | Retrieves a specific task |
| PATCH | `/tasks/{task_id}` | Updates an existing task |
| DELETE | `/tasks/{task_id}` | Deletes a task |

### Interactive API Documentation

FastAPI automatically generates Swagger documentation.

After starting the application, open:

http://localhost:8000/docs

---

## 5. Project Structure

```text
task-management-api/
│
├── .github/
│   └── workflows/
│       └── ci.yml
│
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── database.py
│   ├── models.py
│   └── schemas.py
│
├── grafana/
│   ├── dashboards/
│   │   └── task-api.json
│   └── provisioning/
│       ├── dashboards/
│       │   └── dashboard.yml
│       └── datasources/
│           └── prometheus.yml
│
├── tests/
│   └── test_main.py
│
├── .dockerignore
├── .env.example
├── .gitignore
├── Dockerfile
├── docker-compose.yml
├── prometheus.yml
├── requirements.txt
└── README.md
```

---

## 6. Prerequisites

Make sure the following tools are installed:

- Docker Desktop
- Docker Compose
- Git
- Python 3.12 or later (for local testing)

---

## 7. Environment Configuration

The project uses environment variables for local configuration.

Create a `.env` file from the provided example:

**Windows PowerShell:**

```powershell
if (!(Test-Path .env)) {
    Copy-Item .env.example .env
}
```

Configure the Grafana credentials in `.env`:

```env
GRAFANA_ADMIN_USER=admin
GRAFANA_ADMIN_PASSWORD=your_local_password
```

Use your own local password instead of the example value.

The `.env` file is excluded from Git through `.gitignore`. Never commit real passwords, access tokens or private keys.

---

## 8. Running with Docker Compose

Build and start the application and monitoring services:

```powershell
docker compose up --build -d
```

Check the running services:

```powershell
docker compose ps
```

### Available Services

| Service | URL | Description |
|---|---|---|
| FastAPI Swagger | http://localhost:8000/docs | API documentation |
| Health Endpoint | http://localhost:8000/health | Application health |
| Prometheus | http://localhost:9090 | Metrics collection |
| Grafana | http://localhost:3000 | Monitoring dashboard |

Grafana credentials are configured through the `.env` file.

To stop the services:

```powershell
docker compose down
```

---

## 9. Monitoring with Prometheus and Grafana

The application exposes a `/metrics` endpoint using the Prometheus client library.

The main application metrics include:

- `http_requests_total`: Total HTTP requests.
- `http_request_duration_seconds`: HTTP request duration.

### Prometheus Configuration

The Prometheus configuration file is `prometheus.yml`.

The monitoring configuration uses:

```yaml
scrape_interval: 5s
```

This specifies how frequently Prometheus collects metrics.

The API target is configured as:

```yaml
targets: ["api:8000"]
```

The hostname `api` refers to the API service within the Docker Compose network.

### Grafana Dashboard

Grafana uses Prometheus as its data source.

The dashboard presents three main monitoring panels:

1. HTTP Requests per Second
2. Request Latency (P95)
3. Error Rate (4xx + 5xx)

The dashboard helps visualize request activity, response latency and unsuccessful HTTP requests.

Generate API traffic to populate the monitoring panels.

---

## 10. Structured Logging

The application uses structured JSON logging.

Log records include information such as:

- Timestamp
- Log level
- Request ID
- HTTP method
- Request path
- Response status code
- Request duration

Application logs are written to standard output and can be inspected through Docker Compose:

```powershell
docker compose logs -f api
```

This makes it possible to inspect application activity and diagnose request-related errors.

---

## 11. Automated Testing

The project uses pytest for automated testing.

The test suite covers:

- Health endpoint response.
- Task creation, listing, updating and deletion.
- Prometheus metrics endpoint.

### Run Tests Locally

Create and activate a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
python -m pip install -r requirements.txt
```

Run the tests:

```powershell
python -m pytest -v
```

---

## 12. Continuous Integration with GitHub Actions

The project uses GitHub Actions for automated testing and Docker image building.

The workflow configuration is located at:

```text
.github/workflows/ci.yml
```

The pipeline includes two jobs:

**Test Job**
- Checks out the repository.
- Sets up Python.
- Installs project dependencies.
- Runs automated tests using pytest.

**Package Job**
- Runs after the test job succeeds.
- Sets up Docker Buildx.
- Builds the Docker image.

The workflow is triggered by pushes and pull requests.

The Docker image is built as part of the CI pipeline but is not automatically pushed to a container registry.

### Latest Successful Workflow

The workflow completed successfully with both the `test` and `package` jobs passing.

Commit: `92ccdbf`

[View GitHub Actions](https://github.com/omerarsln427/task-management-api/actions)

---

## 13. Limitations and Future Improvements

The current implementation provides a small demonstration environment for deployment and monitoring concepts.

Possible future improvements include:

- Persistent database storage.
- Additional automated tests.
- API authentication and authorization.
- Monitoring alerts for high error rates.
- Container image publishing to GitHub Container Registry.
- Centralized log management with Grafana Loki.
- Distributed tracing with OpenTelemetry and Jaeger.

---

## 14. Author

**Ömer Arslan**  
Student ID: 20222022427  
Department: Software Engineering  
Course: ESOF401 – Software Deployment & Maintenance  
Academic Year: 2026–2027

GitHub:  
https://github.com/omerarsln427