#!/bin/bash

echo "🔧 Creating DocFlow AI folder structure..."

# Root project folder
mkdir -p docflow-ai
cd docflow-ai || exit 1

########################
# Backend structure
########################

mkdir -p app/api/v1/dashboards
mkdir -p app/core
mkdir -p app/schemas
mkdir -p app/models
mkdir -p app/services
mkdir -p app/workers

# Python package markers
touch app/__init__.py
mkdir -p app/api
touch app/api/__init__.py
touch app/api/v1/__init__.py
touch app/core/__init__.py
touch app/schemas/__init__.py
touch app/models/__init__.py
touch app/services/__init__.py
touch app/workers/__init__.py

# API v1 endpoints
touch app/api/v1/anonymous.py
touch app/api/v1/auth.py
touch app/api/v1/users.py
touch app/api/v1/documents.py
touch app/api/v1/extractions.py
touch app/api/v1/reports.py
touch app/api/v1/ranking.py

# Dashboard endpoints
touch app/api/v1/dashboards/hr.py
touch app/api/v1/dashboards/accounting.py
touch app/api/v1/dashboards/legal.py
touch app/api/v1/dashboards/real_estate.py
touch app/api/v1/dashboards/logistics.py
touch app/api/v1/dashboards/medical.py

# Services
touch app/services/groq_service.py
touch app/services/r2_service.py
touch app/services/otp_service.py
touch app/services/report_service.py

# Core + main
touch app/core/config.py
touch app/core/db.py
touch app/main.py

########################
# Frontend structure (Next.js App Router)
########################

mkdir -p frontend/app
mkdir -p "frontend/app/(anonymous)"
mkdir -p frontend/app/auth/otp
mkdir -p frontend/app/dashboard
mkdir -p frontend/app/dashboard/hr
mkdir -p frontend/app/dashboard/accounting
mkdir -p frontend/app/dashboard/legal
mkdir -p frontend/app/dashboard/real-estate
mkdir -p frontend/app/dashboard/logistics
mkdir -p frontend/app/dashboard/medical

# Frontend placeholder files
touch "frontend/app/(anonymous)/page.tsx"
touch frontend/app/auth/otp/page.tsx
touch frontend/app/dashboard/page.tsx
touch frontend/app/dashboard/hr/page.tsx
touch frontend/app/dashboard/accounting/page.tsx
touch frontend/app/dashboard/legal/page.tsx
touch frontend/app/dashboard/real-estate/page.tsx
touch frontend/app/dashboard/logistics/page.tsx
touch frontend/app/dashboard/medical/page.tsx
touch frontend/app/layout.tsx

########################
# Root project files
########################

touch Dockerfile
touch docker-compose.yml
touch railway.json
touch requirements.txt
touch README.md

# GitHub Actions
mkdir -p .github/workflows
touch .github/workflows/deploy.yml

echo "✅ DocFlow AI folder structure created successfully!"
echo "Location: $(pwd)"
