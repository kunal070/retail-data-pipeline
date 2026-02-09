# Run this from inside retail-data-pipeline folder
# PowerShell: .\create_structure.ps1

# Data Generator
New-Item -ItemType Directory -Force -Path "data-generator/app/generators"
New-Item -ItemType Directory -Force -Path "data-generator/app/models"

# Notebooks
New-Item -ItemType Directory -Force -Path "notebooks"

# Snowflake
New-Item -ItemType Directory -Force -Path "snowflake/setup"
New-Item -ItemType Directory -Force -Path "snowflake/teardown"

# dbt
New-Item -ItemType Directory -Force -Path "dbt_retail/models/staging"
New-Item -ItemType Directory -Force -Path "dbt_retail/models/intermediate"
New-Item -ItemType Directory -Force -Path "dbt_retail/models/marts"
New-Item -ItemType Directory -Force -Path "dbt_retail/tests"
New-Item -ItemType Directory -Force -Path "dbt_retail/macros"

# ADF
New-Item -ItemType Directory -Force -Path "adf/pipeline-configs"

# AI Enrichment
New-Item -ItemType Directory -Force -Path "ai-enrichment/function_app"
New-Item -ItemType Directory -Force -Path "ai-enrichment/prompts"

# Dashboard
New-Item -ItemType Directory -Force -Path "dashboard"

# Docs
New-Item -ItemType Directory -Force -Path "docs"

# Create placeholder files
New-Item -ItemType File -Force -Path "data-generator/app/__init__.py"
New-Item -ItemType File -Force -Path "data-generator/app/generators/__init__.py"
New-Item -ItemType File -Force -Path "data-generator/app/models/__init__.py"
New-Item -ItemType File -Force -Path "data-generator/requirements.txt"
New-Item -ItemType File -Force -Path "dbt_retail/dbt_project.yml"
New-Item -ItemType File -Force -Path "dbt_retail/profiles.yml"

Write-Host "Project structure created!" -ForegroundColor Green
Write-Host ""
Write-Host "Folder tree:" -ForegroundColor Yellow
tree /F
