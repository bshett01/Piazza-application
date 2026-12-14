# Piazza API

Piazza is a discussion API(like a forum or comment board). Registered users can post messages under the topics **Politics, Health, Sport and Tech**, like or dislike other users' posts, add comments, browse posts by topic and status (`Live`/`Expired`), and find the most-active live post in a topic. Posts expire at a set time. After that, they can still be read but accept no new reactions or comments.

**Main technologies:** Python 3.13, FastAPI, SQLAlchemy, SQLite, PyJWT (expiring bearer tokens), pwdlib/Argon2 (password hashing), pytest, Docker, Docker Hub and Google Kubernetes Engine (GKE).

## Prerequisites

- Python 3.13 and `pip`
- Docker (for building and running the image)
- Google Cloud SDK (`gcloud`) and `kubectl` (for the GKE deployment)

Install the dependencies (pinned versions are listed in `requirements.txt`):

```bash
git clone <repository-url>
cd Piazza-application
python -m venv .venv
py -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Configuration

| Variable | Required | Description |
| --- | --- | --- |
| `JWT_SECRET` | Yes | Secret used to sign JWTs. Must be at least 32 characters. |
| `DATABASE_PATH` | No | Location of the SQLite database file. Default: `piazza_app.db` in the project folder. In Docker and Kubernetes it is set to `/data/piazza_app.db`, on a mounted volume. |

`.env.example` shows the format. Use placeholders only, and never commit real secrets:

```dotenv
JWT_SECRET=<random-secret-of-at-least-32-characters>
DATABASE_PATH=./piazza_app.db
```

The application reads these values from environment variables. Set them in your shell:

```bash
# Windows PowerShell:
# $env:JWT_SECRET="<random-secret-of-at-least-32-characters>"
```

## Run locally

```bash
uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

- API documentation (Swagger UI): <http://127.0.0.1:8000/docs>
- Alternative documentation (ReDoc): <http://127.0.0.1:8000/redoc>
- Health check: <http://127.0.0.1:8000/health>

Register at `POST /auth/register` and log in at `POST /auth/login`. Then send the token as `Authorization: Bearer <token>` with every other request.

## Run the tests

```bash
python -m pytest -v
```

Each test uses its own temporary SQLite database and a test-only secret. The tests need no cloud access and no environment variables.

## Cloud Shell environment variables

The Docker and GKE commands below are run in Google Cloud Shell, which has `docker`, `gcloud` and `kubectl` built in. Set these variables once per Cloud Shell session (use your own values; never commit the real secret):

```bash
export PROJECT_ID="cc-bhoomika-2026"
export ZONE="europe-west1-b"
export CLUSTER_NAME="piazza-cluster"
export IMAGE="bhoomika189/piazza-api"

gcloud config set project "$PROJECT_ID"

git clone https://github.com/bshett01/Piazza-application.git
cd Piazza-application
```

Generate a secret with `python3 -c "import secrets; print(secrets.token_urlsafe(48))"`. Check the values with `echo $PROJECT_ID $ZONE $IMAGE:$TAG`. Variables are lost when Cloud Shell restarts, so set them again in a new session.

## Docker

Versioned Docker Hub images:

| Tag | Use |
| --- | --- |
| `bhoomika189/piazza-api:v3` | Initial GKE deployment |
| `bhoomika189/piazza-api:v4` | Update (the `/` endpoint returns `"Piazza API Version 4 is running"`) |

Build and publish from Cloud Shell:

```bash
docker login
docker build -t "$IMAGE:v3" .
docker push "$IMAGE:v3"            # the push output prints the image digest
docker manifest inspect "$IMAGE:v3"
```

Run the container on the GCP VM, with SQLite stored on a named volume outside the container:

```bash
gcloud compute ssh lab-5 --zone=us-central1-c --project="$PROJECT_ID"

# inside the VM
sudo docker run -d --name piazza -p 8000:8000 \
  -e JWT_SECRET="<random-secret-of-at-least-32-characters>" \
  -e DATABASE_PATH=/data/piazza_app.db \
  -v piazza-data:/data \
  bhoomika189/piazza-api:v3
sudo docker ps
```

Then open `http://<vm-external-ip>:8000/docs`. Port 8000 must be allowed by a VPC firewall rule.

## Kubernetes (GKE) deployment

The manifests are in `k8s/`: a PersistentVolumeClaim `piazza-pvc` (1Gi, ReadWriteOnce), a Deployment `piazza-api` (1 replica, `Recreate` strategy, PVC mounted at `/data`, image `bhoomika189/piazza-api:v3`) and a LoadBalancer Service `piazza-api-service` (port 80 to 8000).

Connect to the cluster:

```bash
gcloud container clusters create "$CLUSTER_NAME" --zone "$ZONE" --num-nodes 1 --machine-type e2-medium   # only if it does not exist yet
gcloud container clusters get-credentials "$CLUSTER_NAME" --zone "$ZONE" --project "$PROJECT_ID"
kubectl config current-context
kubectl get nodes
```

Create the JWT secret on the cluster. The value is generated in Cloud Shell and never written to the repository. `openssl rand -hex 16` gives exactly 32 characters, the minimum the app accepts:

```bash
JWT_SECRET_VALUE="$(openssl rand -hex 16)"
kubectl create secret generic piazza-secret \
  --from-literal="JWT_SECRET=$JWT_SECRET_VALUE" \
  --dry-run=client -o yaml | kubectl apply -f -
unset JWT_SECRET_VALUE

# check the length (must be 32 or more)
kubectl get secret piazza-secret -o jsonpath='{.data.JWT_SECRET}' | base64 -d | wc -c
```

If the secret is shorter, the Pod crashes with `RuntimeError: JWT_SECRET must contain at least 32 characters`. Fix the secret, then run `kubectl rollout restart deployment/piazza-api`.

Deploy:

```bash
kubectl apply -f k8s/pvc.yaml
kubectl apply -f k8s/deployment.yaml
kubectl apply -f k8s/service.yaml

kubectl get pods,pvc,svc            # wait until EXTERNAL-IP is set
export EXTERNAL_IP=$(kubectl get svc piazza-api-service -o jsonpath='{.status.loadBalancer.ingress[0].ip}')
curl -i "http://$EXTERNAL_IP/health"   # {"status":"healthy"}
```

API documentation on GKE: `http://<external-ip>/docs`.

### Persistence check

Create a post through `/docs`, then replace the Pod. The Deployment and PVC stay in place:

```bash
kubectl delete pod -l app=piazza-api
kubectl get pods -w                 # a new Pod with a new name starts
curl "http://$EXTERNAL_IP/posts/<post-id>" -H "Authorization: Bearer <token>"
```

### Update to a new version

```bash
docker build -t "$IMAGE:v4" .
docker push "$IMAGE:v4"
kubectl set image deployment/piazza-api piazza-api="$IMAGE:v4"
kubectl rollout status deployment/piazza-api
kubectl describe deployment piazza-api | grep Image
curl "http://$EXTERNAL_IP/"         # {"message":"Piazza API Version 4 is running"}
```

### Cleanup

```bash
kubectl delete -f k8s/service.yaml -f k8s/deployment.yaml -f k8s/pvc.yaml
kubectl delete secret piazza-secret
gcloud container clusters delete "$CLUSTER_NAME" --zone "$ZONE" --project "$PROJECT_ID"

# confirm nothing is left
gcloud container clusters list --project "$PROJECT_ID"
gcloud compute disks list --project "$PROJECT_ID"
```