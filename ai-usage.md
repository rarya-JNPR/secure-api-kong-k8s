I am working as a senior Devops Engineer. You are my AI development partner. Generate a complete, executable repository for **“AI-Native DevOps Assignment 4: Secure API Platform using Kong on Kubernetes.”**

STRICT REQUIREMENTS:

* Deliver the ENTIRE repository with the exact folder structure specified.
* All infrastructure must be declarative (Helm charts + YAML only).
* The stack must run locally on kind or minikube.
* Secrets must never be hardcoded. Use Kubernetes Secrets driven by Helm values.
* Kong must operate in DB-less mode.
* Keep the implementation minimal, clean, and fully functional end-to-end.

REQUIRED DIRECTORY STRUCTURE:

.
├── microservice/
│   ├── app/
│   ├── Dockerfile
│   └── sqlite.db (generated at runtime)
├── helm/
│   ├── user-service/
│   └── kong/
├── kong/
│   ├── plugins/
│   │   └── custom.lua
│   └── kong.yaml
├── k8s/
│   └── deployment.yaml (optional lightweight reference)
├── terraform/ (optional)
├── README.md
└── ai-usage.md

STEP 1 — Select Technology:

- Use Python with FastAPI.
- Use SQLite (auto-create schema at startup).
- Use bcrypt for password hashing.
- Sign JWT tokens using HS256.
- Load JWT secret from environment variable `JWT_SECRET`.

STEP 2 — Build the Microservice:
Implement endpoints:

- POST /login → validate credentials → return signed JWT (30-minute expiration).
- GET /verify → validate token if present (no enforcement).
- GET /users → return list of users (JWT enforcement handled by Kong).
- GET /health → simple public health endpoint.

Database rules:

- Initialize SQLite DB automatically on startup.
- Create users table (id, username unique, password_hash, created_at).
- Insert demo user demo/demo123 (hashed) if not already present.

STEP 3 — Containerization:

- Write a proper Dockerfile for the FastAPI service.
- Ensure SQLite file is writable inside the container.
- Do not embed secrets in the image.

STEP 4 — Helm Chart (helm/user-service):
Include:

- Deployment
- Service
- Secret (JWT_SECRET from values.yaml)
- PersistentVolumeClaim for SQLite
- Liveness and readiness probes pointing to /health
- Fully parameterized values.yaml

STEP 5 — Kong Declarative Configuration (kong/kong.yaml):
Configure:

- Service referencing user-service
- Route /users → protected with JWT plugin
- Routes /health, /verify, /login → publicly accessible
- Rate limiting plugin (10 requests per minute per IP)
- IP restriction plugin with configurable CIDR allowlist
- JWT consumer and credentials, with secret sourced from Kubernetes Secret

STEP 6 — Custom Lua Logic:

- Use Kong pre-function plugin.
- Inject response header: X-Platform: kong-secure-api
- Store Lua code in kong/plugins/custom.lua
- Mount it via ConfigMap and reference in kong.yaml

STEP 7 — Helm Chart (helm/kong):

- Deploy Kong OSS in DB-less mode.
- Mount kong.yaml as ConfigMap.
- Mount custom.lua.
- Use Secrets for JWT configuration.
- values.yaml must expose:

  - allowed CIDRs
  - rate limit settings
  - JWT secret
  - upstream service details

STEP 8 — WAF / DDoS Layer:

- Deploy NGINX Ingress Controller with ModSecurity (OWASP CRS).
- Traffic path must be:
  Client → NGINX + ModSecurity → Kong → user-service
- Provide example malicious request that returns HTTP 403.

STEP 9 — README:
Must contain:

- Architecture diagram (ASCII acceptable).
- Explanation of request flow.
- JWT authentication flow.
- Public vs protected route explanation.
- curl examples for:

  - /health
  - /login
  - /verify
  - /users
- Rate limit test 
- IP restriction test.
- WAF blocking test.
- Full local setup instructions (kind/minikube + Helm install).

FINAL OUTPUT REQUIREMENTS:

- Display complete repository file tree.
- Provide concise run instructions.
- Include acceptance checklist mapping each requirement to its implementation file.

Keep the solution concise, production-structured, and reproducible on any Kubernetes cluster.


Please install, deploy, verify, fix, and finalize the Secure API Platform so it runs end-to-end locally and can also be deployed using Terraform.

Do not provide explanations. Perform the steps logically, validate each stage, correct issues if they arise, and then produce final demo steps I can record.

Mandatory rules

* Do not modify ai-usage.md beyond the single placeholder line.
Keep everything declarative and version-controlled (Helm, YAML, Terraform).

Do not use imperative kubectl apply for core components.

If any chart, template, or config must change, show exact diffs or clear commit-style changes.

Validate every stage using real commands (helm lint, helm template, kind deploy, curl tests).

If anything fails, debug and fix it before moving forward.

The final solution must work locally on macOS using kind.

Primary objectives

Install and verify Helm locally.

Deploy the full stack on a local kind cluster.

Add Terraform under /terraform to provision namespaces and Helm releases.

Validate all required runtime behaviors.

Produce a clean 5-minute demo script with exact commands and expected outputs.

Execution plan

Phase 1 - Helm installation and validation

Detect if Homebrew is installed.

If available, install Helm using brew install helm.

Otherwise, use the official Helm install script.

Verify installation with:

helm version

Validate charts:

helm lint ./helm/user-service

helm lint ./helm/kong

Render templates to confirm no errors:

helm template user-service ./helm/user-service

helm template kong ./helm/kong

If linting or templating fails:

Fix the relevant chart templates.

Re-run lint and template until clean.

Do not proceed until Helm validation passes successfully.

Phase 2 - Local cluster deployment with kind

Ensure kind is installed (prefer brew).

Create cluster:

kind create cluster --name kong-assignment4

Build microservice image:

docker build -t user-service:latest ./microservice

Load image into kind:

kind load docker-image user-service:latest --name kong-assignment4

Deploy via Helm:

Install user-service chart.

Install kong chart (including WAF/Ingress layer).

Wait for readiness:

kubectl get pods -A

kubectl rollout status deployment/<name> -n <namespace>

Determine working access method:

NodePort, ingress, or port-forward.

Document exact working URL.

Validation checklist using curl

Call /health and confirm 200 response.

Call /verify without token and confirm public response.

Call /users without token and confirm 401 or 403.

Call /login to obtain JWT token.

Call /users with Authorization header and confirm 200.

Send more than 10 requests per minute and confirm 429 rate limit.

Send malicious payload and confirm WAF blocks request (403 or similar).

Inspect response headers and confirm X-Platform header from custom Lua logic.

If any validation fails

Debug Helm values or Kong config.

Adjust plugin scoping if necessary.

Redeploy and re-test until all behaviors pass.

Phase 3 - Terraform integration (mandatory)

Create clean structure under /terraform:

versions.tf

providers.tf

variables.tf

main.tf

outputs.tf

terraform.tfvars.example

Use:

kubernetes provider

helm provider

Provision:

Namespace(s)

Kubernetes Secret for JWT (parameterized, not hardcoded)

helm_release for user-service

helm_release for kong

Parameterize:

allowed CIDRs

JWT secret

image repository and tag

service ports

Do not commit real secrets.

Validate:

terraform init

terraform plan

terraform apply

Confirm platform works after Terraform deployment.

Output useful values such as namespace and service access instructions.

Phase 4 - README updates

Add section “Deploy with Helm (manual)” using tested commands.

Add section “Deploy with Terraform”.

Add troubleshooting section.

Include real sample outputs:

helm version

helm lint success

pods ready

curl outputs showing 200, 401/403, 429, WAF block

header injection evidence.

Phase 5 - Final demo script (~5 minutes)

Create a concise recording script including:

Quick architecture overview.

Show public /health.

Show public /verify.

Show /users blocked without token.

Perform login and capture JWT.

Call /users with token (success).

Demonstrate rate limiting (429).

Explain IP allowlist behavior.

Demonstrate WAF blocking malicious request.

Show X-Platform header injected by Lua.

Mention Terraform-based deployment as IaC proof.

Final deliverables

Updated repository including Terraform.

Any necessary chart or config fixes documented.

Evidence of successful deployment and validation.

Exact commands used.

A ready-to-record demo script.