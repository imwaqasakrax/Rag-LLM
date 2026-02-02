# Document QA API

## Setup

1.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```
2.  **Environment Variables**:
    - Rename `.env` (if needed) and fill in your `OPENAI_API_KEY`.
    - If using LangSmith, add `LANGCHAIN_API_KEY` and set `LANGCHAIN_TRACING_V2=true`.

## Running the App

```bash
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`.
The interactive documentation is at `http://localhost:8000/docs`.
The frontend is served at `http://localhost:8000` (if `frontend` folder is correctly placed/mounted).

## Usage

- **Upload**: Go to the UI or use `POST /documents` to upload PDF/TXT files. Use Basic Auth (admin/admin).
- **Query**: Use the UI to ask questions.
- **API**: Check `/docs` for full API details.
