#!/usr/bin/env bash
set -euo pipefail
echo "Configure bucket '${S3_BUCKET_NAME:-deeptrace-media}' on ${S3_ENDPOINT_URL:-http://localhost:9000}."
echo "Use MinIO mc client: mc alias set local \$S3_ENDPOINT_URL \$S3_ACCESS_KEY \$S3_SECRET_KEY && mc mb --ignore-existing local/\${S3_BUCKET_NAME}"
