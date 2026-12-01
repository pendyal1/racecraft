#!/usr/bin/env bash
# Run from the repository root. Explicit project; touches only Racecraft resources.
set -euo pipefail
PROJECT=ieor-4570-f26-ap4839
REGION=us-east1
ACCOUNT=ap4839@columbia.edu
REVISION=$(git rev-parse HEAD)
RUNTIME_SA=1027747864849-compute@developer.gserviceaccount.com
IMAGE="us-east1-docker.pkg.dev/$PROJECT/racecraft/app:$REVISION"
gcloud run services list --project "$PROJECT" --account "$ACCOUNT" --format='value(metadata.name,status.url)'
if ! gcloud artifacts repositories describe racecraft --project "$PROJECT" --location "$REGION" --account "$ACCOUNT" >/dev/null 2>&1; then
  gcloud artifacts repositories create racecraft --project "$PROJECT" --location "$REGION" --account "$ACCOUNT" --repository-format=docker --description='Racecraft application images'
fi
# Initial creation supplies a stable signing secret. Later builds update only named vars.
if ! gcloud run services describe racecraft --project "$PROJECT" --region "$REGION" --account "$ACCOUNT" >/dev/null 2>&1; then
  gcloud builds submit --project "$PROJECT" --account "$ACCOUNT" --tag "$IMAGE" .
  racecraft_env_file=$(mktemp)
  trap 'rm -f "$racecraft_env_file"' EXIT
  chmod 600 "$racecraft_env_file"
  python3 - "$racecraft_env_file" <<'PY'
import json,secrets,sys
with open(sys.argv[1],'w') as f:json.dump({'STATE_SECRET':secrets.token_urlsafe(48),'AGENT_MODE':'vertex','GOOGLE_CLOUD_PROJECT':'ieor-4570-f26-ap4839','GOOGLE_CLOUD_LOCATION':'global','GEMINI_MODEL':'gemini-3.5-flash-lite','MODEL_REQUESTS_PER_HOUR':'40'},f)
PY
  gcloud run deploy racecraft --project "$PROJECT" --account "$ACCOUNT" --region "$REGION" --image "$IMAGE" --service-account "$RUNTIME_SA" --min=0 --max=2 --cpu=1 --memory=512Mi --concurrency=16 --timeout=90 --cpu-throttling --env-vars-file "$racecraft_env_file" --allow-unauthenticated --quiet
else
  gcloud builds submit --project "$PROJECT" --account "$ACCOUNT" --config cloudbuild.yaml --substitutions "COMMIT_SHA=$REVISION" .
fi
gcloud run services describe racecraft --project "$PROJECT" --account "$ACCOUNT" --region "$REGION" --format='value(status.url)'
