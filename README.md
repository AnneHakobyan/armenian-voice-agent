# Armenian Voice AI Support Agent 🎙️

An end-to-end Voice AI customer support agent for Armenian banks,
built with LiveKit (open-source), OpenAI, and ChromaDB.

## Demo

The agent understands and speaks **Armenian** and answers questions
strictly about **Credits**, **Deposits**, and **Branch Locations**
for the following banks:
- Ameriabank
- Araratbank  
- Converse Bank

---

## Architecture
```
User speaks Armenian
        ↓
LiveKit Server (WebRTC audio)
        ↓
STT: OpenAI Whisper (whisper-1, language=hy)
        ↓
RAG: ChromaDB vector search
(finds relevant bank data)
        ↓
LLM: GPT-4o-mini + System Prompt Guardrails
(answers ONLY from retrieved context)
        ↓
TTS: OpenAI TTS (tts-1, nova voice)
        ↓
User hears Armenian response
```

---

## Model Choices & Justification

### STT — OpenAI Whisper (`whisper-1`)
- Best-in-class Armenian language support
- Native integration with LiveKit plugins
- Streaming support for low latency

### LLM — GPT-4o-mini
- Fast response time (critical for voice UX)
- Excellent instruction following for guardrails
- Very low cost (~$0.15/1M tokens)
- Reliably stays within the provided context

### TTS — OpenAI TTS (`tts-1`, `nova` voice)
- Natural sounding voice output
- Fast generation (tts-1 optimized for speed)
- Simple integration with LiveKit

### Vector Store — ChromaDB
- Runs fully locally, no external service needed
- Persistent storage across sessions
- Scales easily to more banks

### Embeddings — `text-embedding-3-small`
- Excellent multilingual support including Armenian
- Very low cost (~$0.00002/1K tokens)
- 1536 dimensions for high accuracy search

---

## Design Decisions

### Scalability
The scraper system uses an abstract `BaseScraper` class.
Adding a new bank requires only one new file inheriting
from `BaseScraper` — no other code changes needed.

### Guardrails
The agent refuses to answer anything outside of:
- Credits (վարկեր)
- Deposits (ավանդներ)  
- Branch Locations (մասնաճյուղեր)

This is enforced at two levels:
1. System prompt instructions to the LLM
2. RAG retrieval only contains bank-specific data

### RAG Grounding
The LLM never uses outside knowledge. Every answer
is grounded in the retrieved ChromaDB context from
the official bank websites.

---

## Project Structure
```
armenian-voice-agent/
├── scraper/
│   ├── base_scraper.py       # Abstract base class for all scrapers
│   ├── ameria_scraper.py     # Ameriabank scraper
│   ├── ararat_scraper.py     # Araratbank scraper
│   ├── converse_scraper.py   # Converse Bank scraper
│   └── run_all.py            # Runs all scrapers
├── ingestion/
│   ├── chunker.py            # Splits text into chunks
│   ├── embedder.py           # Creates OpenAI embeddings
│   └── vector_store.py       # ChromaDB management
├── agent/
│   ├── rag.py                # RAG retrieval engine
│   ├── llm.py                # LLM + guardrails
│   └── main.py               # LiveKit agent entry point
├── config/
│   └── settings.py           # All configuration
├── data/                     # ChromaDB + scraped data (gitignored)
├── livekit.yaml              # LiveKit server config
├── build_knowledge_base.py   # Builds ChromaDB from scraped data
├── test_agent.py             # Tests agent brain without voice
├── requirements.txt
└── .env.example
```

---

## Setup Instructions

### Prerequisites
- Python 3.11+
- Docker Desktop
- OpenAI API key

### 1. Clone the Repository
```bash
git clone https://github.com/AnneHakobyan/armenian-voice-agent.git
cd armenian-voice-agent
```

### 2. Create Virtual Environment
```bash
python -m venv venv

# Windows
venv\Scripts\activate.bat

# Mac/Linux
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
python -m playwright install chromium
```

### 4. Configure Environment
```bash
cp .env.example .env
```
Edit `.env` and add your OpenAI API key:
```
OPENAI_API_KEY=your_openai_api_key_here
LIVEKIT_URL=ws://localhost:7880
LIVEKIT_API_KEY=devkey
LIVEKIT_API_SECRET=devsecret_armenian_bank_agent_2026
```

### 5. Start LiveKit Server
```bash
docker run -d --name livekit-server \
  -p 7880:7880 -p 7881:7881 -p 7882:7882/udp \
  -v $(pwd)/livekit.yaml:/livekit.yaml \
  livekit/livekit-server --config /livekit.yaml
```

**Windows:**
```cmd
docker run -d --name livekit-server -p 7880:7880 -p 7881:7881 -p 7882:7882/udp -v %cd%\livekit.yaml:/livekit.yaml livekit/livekit-server --config /livekit.yaml
```

### 6. Scrape Bank Websites
```bash
python scraper/run_all.py
```

### 7. Build Knowledge Base
```bash
python build_knowledge_base.py
```

### 8. Run the Agent
```bash
python agent/main.py dev
```

### 9. Test with Voice
1. Go to https://agents-playground.livekit.io
2. Click Settings and enter:
   - URL: `ws://localhost:7880`
   - API Key: `devkey`
   - API Secret: `devsecret_armenian_bank_agent_2026`
3. Click Connect
4. Speak Armenian into your microphone

---

## Testing Without Voice
```bash
python test_agent.py
```

---

## Adding a New Bank

1. Create `scraper/newbank_scraper.py`
2. Inherit from `BaseScraper`
3. Define URLs for credits, deposits, branches
4. Add to `scraper/run_all.py`
5. Re-run scraper and rebuild knowledge base

That's it — no other changes needed.

---

## Cost Estimate
| Component | Estimated Cost |
|---|---|
| Embeddings (build KB) | ~$0.001 |
| STT per conversation | ~$0.10 |
| LLM per conversation | ~$0.02 |
| TTS per conversation | ~$0.05 |
| **Total for testing** | **< $5** |

---

## Supported Topics
✅ Credits (վարկեր)  
✅ Deposits (ավանդներ)  
✅ Branch Locations (մասնաճյուղեր)  
❌ All other topics (agent politely refuses)