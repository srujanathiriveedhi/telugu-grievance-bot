# Telugu Citizen Grievance Bot — Agentic AI

An agentic AI system that collects citizen grievances in Telugu,
classifies them to the correct government department from 15 departments,
routes them to the right officer, and saves every ticket to a database.

---

## What This Project Does

Citizens type their grievance in Telugu. The agentic AI reads it,
figures out which of the 15 government departments owns the problem,
finds the right officer for that department, creates a ticket, and
saves it to a database. Everything is visible in a simple chat interface
with a live ticket history table.

---

## Screenshots

### Chat Interface
![UI Overview](output/ui_overview.png)

### Ticket Detail
![Ticket Detail](output/ticket_detail.png)

---

## Pipeline
```
Citizen types grievance in Telugu
              ↓
  Classification Agent
  - Reads the grievance
  - Selects 1 department from 15
  - Self-verifies the answer
  - If unsure → asks citizen one clarifying question
  - If fails completely → escalates to human review
              ↓
  Routing Agent
  - Looks up the designated officer for that department
  - Validates officer is active and correct match
  - If no valid officer → escalates
              ↓
  Ticket created and saved to SQLite database
              ↓
  Citizen sees result in chat UI
  Ticket appears in history table
```

---

## Tech Stack

| Layer | Technology |
|---|---|
| LLM | Mistral AI (mistral-small-latest) |
| Backend | FastAPI + Uvicorn |
| Database | SQLite via SQLAlchemy async |
| Frontend | Single HTML file (vanilla JS) |
| Environment | Conda (Python 3.11) |

---

## Project Structure
```
telugu-grievance-bot/
├── backend/
│   ├── agents/
│   │   ├── classification_agent.py
│   │   └── routing_agent.py
│   ├── tools/
│   │   ├── tool_definitions.py
│   │   ├── classify_tool.py
│   │   ├── verify_tool.py
│   │   ├── clarify_tool.py
│   │   ├── registry_tool.py
│   │   └── validate_officer_tool.py
│   ├── database/
│   │   ├── models.py
│   │   └── db.py
│   ├── data/
│   │   ├── departments.json
│   │   └── officers.json
│   ├── main.py
│   └── config.py
├── frontend/
│   └── index.html
├── environment.yml
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

---

## How to Run

### 1. Clone the repository
```bash
git clone https://github.com/your-username/telugu-grievance-bot.git
cd telugu-grievance-bot
```

### 2. Create and activate Conda environment
```bash
conda env create -f environment.yml
conda activate grievance-bot
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
pip install aiofiles
```

### 4. Set up environment variables
```bash
copy .env.example .env
```
Open `.env` and add your Mistral API key:
```
MISTRAL_API_KEY=your_key_here
DATABASE_URL=sqlite+aiosqlite:///./grievances.db
```

### 5. Run the server
```bash
uvicorn backend.main:app --reload --port 8001
```

### 6. Open the UI
```
http://127.0.0.1:8001
```

### 7. Open API docs
```
http://127.0.0.1:8001/docs
```

---

## Every Time You Come Back
```bash
cd telugu-grievance-bot
conda activate grievance-bot
uvicorn backend.main:app --reload --port 8001
```

---