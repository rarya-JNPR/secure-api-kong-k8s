
#Secure API Platform with Kong OSS on Kubernetes

This repository provides a secure, self-managed API platform built on Kong OSS and Kubernetes, featuring a sample User microservice**. The platform includes authentication, rate limiting, IP-based access control, and a DDoS/WAF protection layer.

## Key components:
NGINX Ingress Controller + ModSecurity – WAF/DDoS protection
Kong Gateway – API gateway with JWT authentication and rate limiting
User Service – FastAPI microservice with SQLite database


## High Level Architecture Overview

Client → NGINX Ingress (ModSecurity) → Kong Gateway → User Service (FastAPI + SQLite)


## API Endpoints

| Method | Endpoint  | Description              | Auth Required |
| ------ | --------- | ------------------------ | ------------- |
| POST   | `/login`  | Generates a JWT token    | ❌ No          |
| GET    | `/verify` | Verifies JWT if provided | ❌ No          |
| GET    | `/users`  | Returns list of users    | ✅ Yes         |
| GET    | `/health` | Health check endpoint    | ❌ No          |


## JWT Authentication Flow

1. **Login:** Client posts credentials to `/login`.
2. **Token Issuance:** User Service returns a JWT signed with `JWT_SECRET`.
3. **Access Protected Endpoints:** Client calls `/users` with `Authorization: Bearer <token>`.
4. **Validation:** Kong JWT plugin verifies the token before forwarding the request.


## Example API Usage

Login: POST http://localhost:8000/login -H "Content-Type: application/json" -d '{"username":"admin","password":"password"}'
Public health: GET http://localhost:8000/health
Public verify: GET http://localhost:8000/verify -H "Authorization: Bearer <JWT_TOKEN>"
Protected users: GET http://localhost:8000/users -H "Authorization: Bearer <JWT_TOKEN>"


## Infrastructure Requirements

* Kubernetes cluster
* Helm
* Docker
* NGINX Ingress Controller with ModSecurity enabled
* Kong OSS deployed in **db-less mode**


## Local Setup (Minikube)

### 1. Start Minikube

minikube start


### 2. Build and Load Microservice Image

cd microservice
docker build -t user-service:latest .
minikube image load user-service:latest


### 3. Deploy User Service

helm install user-service ./helm/user-service \
  --set app.jwtSecret=change-me


### 4. Deploy Kong Gateway

helm install kong ./helm/kong \
  --set jwt.secret=change-me


### 5. Deploy NGINX Ingress + ModSecurity

helm repo add ingress-nginx https://kubernetes.github.io/ingress-nginx
helm repo update
helm install ingress-nginx ingress-nginx/ingress-nginx \
  -f k8s/nginx-ingress-values.yaml



### IP Whitelisting

* Update the allowlist in `helm/kong/values.yaml`.
* Requests from **non-allowed IPs** return **HTTP 403**.

### DDoS Protection (ModSecurity)

* Add query parameter `?test=bad` to any endpoint.
* Expect **HTTP 403** from ModSecurity.

---

## Repository Structure
microservice/   # FastAPI + SQLite
kong/           # Declarative config and Lua modules
helm/           # Helm charts
k8s/            # NGINX Ingress + ModSecurity values
psd.md





