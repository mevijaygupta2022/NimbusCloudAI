#!/bin/bash
# Run from project root. Verifies the frontend container can reach the backend.
# Usage: ./scripts/check-backend-from-frontend.sh
set -e
echo "Checking if frontend container can reach backend:8000..."
docker compose exec frontend python -c "
import requests
try:
    r = requests.get('http://backend:8000/health', timeout=5)
    print(f'Backend /health status: {r.status_code}')
    if r.status_code == 200:
        print('OK: Frontend can reach backend.')
    else:
        print('Unexpected status.')
except Exception as e:
    print(f'FAIL: {e}')
    exit(1)
"
