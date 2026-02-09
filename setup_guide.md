# Unit 1.2 & 1.3 — Setup Commands (Windows)

## STEP 1: Create Project Folder
Open PowerShell/Terminal and run:
```powershell
cd C:\Users\kunal\OneDrive\Desktop
mkdir retail-data-pipeline
cd retail-data-pipeline
git init
```

## STEP 2: Check What You Already Have
Run each — note which ones fail:
```powershell
python --version
pip --version
node --version
npm --version
git --version
az --version
```

## STEP 3: Install Missing Tools

### Python packages
```powershell
pip install fastapi uvicorn faker pydantic python-dotenv snowflake-connector-python requests jupyter pandas matplotlib streamlit httpx
```

### dbt
```powershell
pip install dbt-snowflake
dbt --version
```

### Azure CLI (if not installed)
Download from: https://aka.ms/installazurecliwindows
Then verify:
```powershell
az --version
az login
```

## STEP 4: Verify All Tools
```powershell
python --version
dbt --version
az --version
git --version
```
