import os
from dotenv import load_dotenv

load_dotenv()

MISTRAL_API_KEY            = os.getenv("MISTRAL_API_KEY")
DATABASE_URL               = os.getenv("DATABASE_URL", "sqlite+aiosqlite:///./grievances.db")
MODEL_NAME                 = "mistral-small-latest"
MAX_AGENT_TURNS            = 10
CONFIDENCE_THRESHOLD       = 0.75
MAX_CLASSIFICATION_RETRIES = 3
MAX_ROUTING_RETRIES        = 2