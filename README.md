# User Metadata Service – Resilient Backend Microservice

Author: Jatin Gopal Shahare  
Branch: jatin-shahare  

This project implements a production-grade User Metadata Service with reliability patterns, observability, and Kubernetes deployment as part of the CODEVYASA SRE Assignment.

---

## 1. Features

### APIs
POST /user  
Create a new user.

GET /user/{id}  
Fetch user metadata.

Fields stored:
- user_id
- name
- email
- phone
- created_at

---

## 2. Reliability Features

### Idempotency
Supports Idempotency-Key header.
Duplicate requests return same response without creating new records.

### Retry with Exponential Backoff + Jitter
Database writes use retry logic to handle transient failures.

### Circuit Breaker
Database failures are protected using circuit breaker pattern to avoid cascading failures.

### Metrics
Prometheus metrics exposed at /metrics.

Metrics collected:
- total_requests
- success_count
- failure_count
- request_latency_ms

### Logging
Logs include:
- request_id
- latency
- error summary

Logs collected using Kubernetes kubectl logs.

---

## 3. Tech Stack

- FastAPI
- SQLAlchemy
- Prometheus Client
- Docker
- Kubernetes (Minikube)
- Grafana + Prometheus
- Python 3.11

---

## 4. Project Structure


user-metadata-service/
│
├── app/
│ ├── main.py
│ ├── crud.py
│ ├── db.py
│ ├── models.py
│ ├── schemas.py
│ ├── middleware/
│ └── resilience/
│
├── k8s/
├── docs/
├── Dockerfile
└── requirements.txt


---

## 5. Running Locally with Docker

### Build Image


docker build -t user-metadata-service .


### Run Container


docker run -p 8000:8000 user-metadata-service


### Test APIs


http://localhost:8000/docs


---

## 6. Kubernetes Deployment

### Prerequisites

Install tools:

- Docker Desktop
- kubectl
- Minikube
- Helm

Start cluster:


minikube start


---

### Deploy Service


kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/deployment.yaml
kubectl apply -f k8s/service.yaml
kubectl apply -f k8s/hpa.yaml
kubectl apply -f k8s/pdb.yaml


Check status:


kubectl get pods -n user-metadata
kubectl get svc -n user-metadata


Access service:


minikube service user-metadata -n user-metadata


OR


kubectl port-forward svc/user-metadata 8000:80 -n user-metadata


---

## 7. Observability Setup

### Install Prometheus + Grafana


helm repo add prometheus-community https://prometheus-community.github.io/helm-charts

helm install monitoring prometheus-community/kube-prometheus-stack -n monitoring --create-namespace


Access Grafana:


kubectl port-forward svc/monitoring-grafana 3000:80 -n monitoring


Login:
admin / prom-operator

---

### Dashboard Panels Created

- Request Volume
- Error Rate
- Latency p95
- CPU Usage
- Memory Usage
- Pod Count

---

## 8. Logging

Generate logs:


curl -X POST http://SERVICE_URL/user
-H "Idempotency-Key: test123"
-d '{...}'


View logs:


kubectl logs -n user-metadata deploy/user-metadata --tail=100


Logs include request_id and latency.

---

## 9. Tracing (Design)

Tracing would be implemented using OpenTelemetry:

FastAPI → OpenTelemetry SDK → Jaeger or Datadog backend.

Each request becomes a trace with spans for:
- API call
- DB write
- Retry logic
- Circuit breaker

---

## 10. SLO Document

See docs/SLO.md

Targets:
- Availability: 99.9%
- Latency: p95 < 200ms
- Error rate: < 0.1%

---

## 11. Screenshots Included

- Kubernetes pods
- Grafana dashboard
- Logs with request_id
- Metrics endpoint

---

## 12. Future Improvements

- Distributed tracing with OpenTelemetry
- Chaos testing for DB failures
- Auto scaling based on latency
- Fluent Bit log shipping
- CI/CD pipeline

---

## 13. Author

Jatin Gopal Shahare  
DevOps Engineer – AWS Azure Kubernetes Terraform  

Email: jatin.gopal.shahare@gmail.com
