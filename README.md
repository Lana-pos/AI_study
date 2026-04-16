# 🚀 Personal Study Agent with Vertex AI and Google Cloud

This project is a personal AI tutor. It explains concepts simply, generates flashcards, creates quizzes, and tracks study progress.

This README is written for a Google Cloud / Vertex AI setup.

## ✅ What this project does

- **Explains topics** in beginner-friendly language
- **Generates flashcards** for review
- **Creates quizzes** with multiple-choice questions
- **Tracks progress** and identifies weak areas
- **Exposes a REST API** via FastAPI

## 🧾 Prerequisites

- Python 3.13+
- Google Cloud account
- Google Cloud project with Vertex AI enabled
- Service account key JSON file (`gcloud.json`)
- `gcloud` CLI installed (recommended)

## 🔧 Step-by-step setup

### 1. Clone the repository

```bash
cd /home/spostica/AI_agent_study
cd 42-Agent-workshop
```

### 2. Create a Google Cloud service account for Vertex AI

1. Open Google Cloud Console: `https://console.cloud.google.com/`
2. Select your project.
3. Go to **IAM & Admin** → **Service Accounts**.
4. Click **Create Service Account**.
5. Give it a name like `vertex-ai-agent`.
6. Grant roles:
   - `Vertex AI User`
   - `Storage Object Viewer`
   - `Service Account User`
7. Click **Create and continue**.
8. In the service account page, go to **Keys**.
9. Click **Add Key** → **Create new key** → **JSON**.
10. Download the file and save it as `gcloud.json` in the project root.

### 3. Place the service account file in the project root

The file should be:

```text
/home/spostica/AI_agent_study/42-Agent-workshop/gcloud.json
```

### 4. Create your `.env` file

Copy the template and update the values:

```bash
cp template.env .env
```

Open `.env` and set:

```env
GOOGLE_APPLICATION_CREDENTIALS=gcloud.json
VERTEX_LOCATION=europe-west1
PROJECT_ID=your-google-project-id
DATABASE_URL=sqlite:///./data/study_data.json
DEBUG=true
```

> `PROJECT_ID` should be the ID of your Google Cloud project, not the path to your JSON file.

### 5. Install Python dependencies

```bash
pip install -r requirements.txt
```

### 6. Initialize the local database

The project uses JSON storage under `data/`.

```bash
python -c "from app.services.database import reset_database; reset_database()"
```

### 7. Run the API server

```bash
python -m app.main
```

Open the API docs in your browser:

```text
http://localhost:8000/docs
```

## 🧪 Run the test suite

```bash
python test_study_agent.py
```

## 📡 Available endpoints

- `GET /assistant/welcome` — Start the study agent
- `POST /assistant/chat` — Chat with the tutor
- `POST /assistant/explain` — Get a topic explanation
- `POST /assistant/flashcards` — Generate flashcards
- `POST /assistant/quiz` — Generate a quiz
- `POST /assistant/quiz/submit` — Submit quiz answers
- `GET /assistant/progress` — View learning progress

## 💡 Example requests

### Chat with the agent

```bash
curl -X POST http://localhost:8000/assistant/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Explain neural networks and quiz me"}'
```

### Generate flashcards

```bash
curl -X POST http://localhost:8000/assistant/flashcards \
  -H "Content-Type: application/json" \
  -d '{"topic": "photosynthesis"}'
```

### Generate a quiz

```bash
curl -X POST http://localhost:8000/assistant/quiz \
  -H "Content-Type: application/json" \
  -d '{"topic": "machine learning"}'
```

### Submit quiz answers

```bash
curl -X POST http://localhost:8000/assistant/quiz/submit \
  -H "Content-Type: application/json" \
  -d '{"answers": ["A", "B", "C", "A", "B"]}'
```

### Get progress

```bash
curl http://localhost:8000/assistant/progress
```

## 🏗️ Project structure

```
42-Agent-workshop/
├── .env
├── gcloud.json
├── app/
│   ├── main.py
│   ├── models/
│   │   └── retail.py
│   ├── routers/
│   │   └── assistant.py
│   └── services/
│       ├── agent.py
│       └── database.py
├── data/
│   ├── initial_study_data.json
│   └── study_data.json
├── test_study_agent.py
├── requirements.txt
├── template.env
└── README.md
```

## 📌 Notes

- This project is configured for Google Cloud Vertex AI.
- Never commit `gcloud.json` or `.env` to version control.
- If the server fails to start, confirm `GOOGLE_APPLICATION_CREDENTIALS` points to `gcloud.json` and `PROJECT_ID` is your actual Google Cloud project ID.

## 🚀 Start learning

Once the server is running, use the `POST /assistant/chat` endpoint or visit `http://localhost:8000/docs` to interact with the agent.
