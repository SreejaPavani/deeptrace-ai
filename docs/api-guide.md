# API Guide

Base URL: `http://localhost:8000/api/v1`

Interactive OpenAPI documentation is available at `http://localhost:8000/docs` when the backend is running.

## Quick Flow (cURL)

```bash
# 1. Authenticate
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"analyst@deeptrace.ai","password":"DeepTrace!2026"}'

# 2. Upload an image
curl -X POST http://localhost:8000/api/v1/media/upload \
  -H "Authorization: Bearer <TOKEN>" \
  -F "file=@sample.jpg"

# 3. Start forensic analysis
curl -X POST http://localhost:8000/api/v1/analyses \
  -H "Authorization: Bearer <TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{"media_id":"<MEDIA_ID>","model_profile":"balanced"}'

# 4. Generate PDF report
curl -X POST http://localhost:8000/api/v1/analyses/<ANALYSIS_ID>/reports \
  -H "Authorization: Bearer <TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{"title":"Case Review","include_heatmaps":true}'
```
