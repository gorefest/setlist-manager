# Setlist Application Setup
## How to Run the Server

### 1. Set Up Your Virtual Environment
#### Create the environment
```Bash
python -m venv .venv
```
#### Activate it (Mac/Linux):
```Bash
source .venv/bin/activate
```
## 2. Install Required Packages

```Bash
pip install -r requirements.txt
```

## 3. Launch the Application
```Bash
uvicorn src.main:app --reload
```
How to Access the API Docs

Once your server is running, open your web browser and navigate to:

    Interactive Swagger Documentation: http://127.0.0.1:8000/docs
    Alternative Redocly Documentation: http://127.0.0.1:8000/redoc
