import os
from dotenv import load_dotenv

load_dotenv()

# API Keys
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# LiveKit
LIVEKIT_URL = os.getenv("LIVEKIT_URL")
LIVEKIT_API_KEY = os.getenv("LIVEKIT_API_KEY")
LIVEKIT_API_SECRET = os.getenv("LIVEKIT_API_SECRET")

# Models
STT_MODEL = "whisper-1"
LLM_MODEL = "gpt-4o-mini"
TTS_MODEL = "tts-1"
TTS_VOICE = "nova"

# Banks to scrape
BANKS = {
    "ameria": {
        "name": "Ameriabank",
        "urls": {
            "credits": "https://ameriabank.am/Page.aspx?id=423&lang=1",
            "deposits": "https://ameriabank.am/Page.aspx?id=422&lang=1",
            "branches": "https://ameriabank.am/Page.aspx?id=55&lang=1",
        }
    },
    "ararat": {
        "name": "Araratbank",
        "urls": {
            "credits": "https://www.araratbank.am/hy/sparoxakan-varker/",
            "deposits": "https://www.araratbank.am/hy/avandner/",
            "branches": "https://www.araratbank.am/hy/branches/",
        }
    },
    "converse": {
        "name": "Converse Bank",
        "urls": {
            "credits": "https://www.conversebank.am/en/loans/",
            "deposits": "https://www.conversebank.am/en/deposits/",
            "branches": "https://www.conversebank.am/en/branches/",
        }
    }
}

# Topics the agent is allowed to answer
ALLOWED_TOPICS = ["credits", "deposits", "branches"]

# ChromaDB
CHROMA_DB_PATH = "./data/chroma_db"
COLLECTION_NAME = "bank_knowledge"