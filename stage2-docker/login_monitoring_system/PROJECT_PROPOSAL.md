# CET322 Course Project Proposal
## Login Monitoring System

### Track
Track D — Cybersecurity.

### Problem
Small applications need a simple way to observe login activity and identify repeated failed login attempts. Without a monitoring view, repeated failures may be difficult for an administrator to notice.

### Proposed solution
A small web-based Login Monitoring System that records simulated successful and failed login attempts, displays recent events, and raises a dashboard alert when the same username and source IP produce at least three failed attempts within ten minutes.

### Users
- System administrator: reviews login activity and alerts.
- Demonstration user: submits synthetic login events to test the monitoring rules.

### Main components
1. Flask web application: receives demo events, applies the alert rule, and displays the dashboard.
2. PostgreSQL database: stores login event records.

### Proposed architecture
The same application will be deployed in four models:
1. Virtual machine: Ubuntu VM, Flask application served through Nginx, and PostgreSQL on the VM.
2. Containers: Flask application and PostgreSQL run as two containers on a Docker network; database data is stored in a persistent volume.
3. Kubernetes: Flask application runs in a Kubernetes Deployment with two replicas and is exposed through a Service. Self-healing and scaling will be demonstrated.
4. Hybrid: PostgreSQL runs on the Ubuntu VM while the Flask application runs in containers managed by Kubernetes and connects to the database VM.

### Scope and data
The project uses synthetic demonstration events only. It does not collect real credentials, store passwords, or monitor third-party systems.
