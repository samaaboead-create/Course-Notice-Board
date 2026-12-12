# Login Monitoring System — CET322

A small educational web application for recording **synthetic** login events and flagging repeated failures.

## Components
- Flask web application (Python)
- PostgreSQL database
- Docker Compose for the two-container deployment
- Kubernetes Deployment and Service manifests in `k8s/`
- Nginx reverse-proxy configuration in `nginx/`

## Run with Docker Compose (Stage 2 development)
Requirements: Docker Engine / Docker Desktop with Compose.

```bash
docker compose up --build
```

Open `http://localhost:5000`.

To stop the containers:

```bash
docker compose down
```

To stop and also delete the database volume (this permanently deletes the saved demo records):

```bash
docker compose down -v
```

## Test the alert
On the dashboard, submit three `Failed` attempts using the same demo username and source IP within ten minutes. The dashboard should show an alert.

## Health endpoint
Open `http://localhost:5000/health`. It should return a JSON status when the database is available.

## Stage 1 VM notes
1. Create an Ubuntu Server VM in VirtualBox.
2. Install Python, pip, PostgreSQL and Nginx.
3. Create the PostgreSQL database/user matching the environment variables in `app.py`.
4. Install Python dependencies with `pip install -r requirements.txt`.
5. Run the application with Gunicorn bound to `127.0.0.1:5000`.
6. Copy `nginx/login-monitor.conf` to `/etc/nginx/sites-available/`, enable it, test Nginx configuration, and reload Nginx.
7. Open the VM's IP address from the host browser.

Do not expose PostgreSQL to untrusted networks. For the lab, allow only the required VM/cluster connectivity.

## Kubernetes notes (Stage 3 / Stage 4 preparation)
The manifest in `k8s/app-deployment.yaml` expects an image named `login-monitor:1.0` and a reachable PostgreSQL server. The database IP and password are placeholders and must be configured for the actual lab environment before applying the manifest.

For a local Minikube image build:

```bash
eval $(minikube docker-env)
docker build -t login-monitor:1.0 .
kubectl apply -f k8s/app-deployment.yaml
kubectl get deployments,pods,services
```

The Kubernetes manifest is a starting configuration, not proof that Stage 3 or Stage 4 is complete. Verify Pod readiness, Service access, self-healing, scaling, and database connectivity during implementation.

## Data model
`login_attempts(id, username, source_ip, status, attempted_at)`

Alert rule: at least 3 failed attempts for the same username and source IP in the last 10 minutes.

## Safety and scope
This is a classroom demonstration using synthetic events only. It does not authenticate real accounts, store passwords, or scan/attack any external system.
