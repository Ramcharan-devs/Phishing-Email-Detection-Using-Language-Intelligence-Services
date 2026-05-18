# Phishing Email Detection Using Language Intelligence Services

A phishing email detection system that uses Large Language Models (LLMs) to analyze email content and identify phishing attempts. The system provides semantic caching for consistent, deterministic results across sessions.

## Overview

This project presents a phishing email detection system that focuses on understanding the contextual meaning and intent of email content rather than relying on fixed filtering rules. The system provides advantages such as improved adaptability to evolving phishing strategies, reduced dependency on manual rule updates, and better user awareness through confidence-based risk assessment. The project flow begins with email content ingestion, followed by semantic analysis using Groq's LLM API. Results are cached using vector embeddings for deterministic outputs - the same email content will always produce the same classification, even after system restarts.

## Features

- **LLM-Powered Analysis** - Uses Llama 3.3 70B via Groq for contextual understanding
- **Semantic Caching** - Same email content always returns same result (persistent)
- **Structured Output** - Classification, confidence score, risk level, and detailed indicators
- **Multiple Detection Indicators** - Urgency tactics, suspicious links, credential requests, etc.
- **Simple Web Interface** - Streamlit-based form for easy email analysis

## Classification States

| State | Condition | Risk Level |
|-------|-----------|------------|
| **LEGITIMATE** | No phishing indicators, appears genuine | LOW (green) |
| **SUSPICIOUS** | Some red flags but not definitive | MEDIUM (yellow) |
| **PHISHING** | Clear phishing attempt with multiple indicators | HIGH (red) |

---

## Project Structure

```
project5/
│
├── app.py              # Streamlit web interface
├── config.py           # Configuration and thresholds
├── detector.py         # Main detection orchestrator
├── llm_providers.py    # Groq LLM integration
├── cache.py            # Semantic cache with ChromaDB
│
├── requirements.txt    # Python dependencies
├── README.md           # This file
├── .env.example        # API key template
│
├── chroma_db/          # Persistent vector cache (auto-created)
│   └── ...             # SQLite + embeddings data
│
└── test_emails/        # Sample emails for testing
    ├── phishing/       # 10 phishing email samples
    └── legitimate/     # 10 legitimate email samples
```

## Module Descriptions

| Module | Purpose |
|--------|---------|
| `app.py` | Streamlit web interface with form input and result display |
| `config.py` | Configuration for API keys, models, and cache thresholds |
| `detector.py` | Orchestrates cache lookup and LLM analysis |
| `llm_providers.py` | Groq API integration with system prompt for phishing detection |
| `cache.py` | Semantic cache using ChromaDB + sentence-transformers embeddings |

---

## Installation

### Prerequisites

- Python 3.9 - 3.11 (recommended: 3.10)
- Groq API Key (free)
- Windows / Linux / macOS

---

### Step 1: Install pyenv (Recommended)

pyenv allows you to manage multiple Python versions easily.

#### Windows (using pyenv-win)

```powershell
# Install pyenv-win using PowerShell (run as Administrator)
Invoke-WebRequest -UseBasicParsing -Uri "https://raw.githubusercontent.com/pyenv-win/pyenv-win/master/pyenv-win/install-pyenv-win.ps1" -OutFile "./install-pyenv-win.ps1"; &"./install-pyenv-win.ps1"

# Close and reopen terminal

# Verify installation
pyenv --version

# Install Python 3.10.11
pyenv install 3.10.11
```

#### Linux / macOS

```bash
# Install pyenv
curl https://pyenv.run | bash

# Add to ~/.bashrc or ~/.zshrc
echo 'export PYENV_ROOT="$HOME/.pyenv"' >> ~/.bashrc
echo 'command -v pyenv >/dev/null || export PATH="$PYENV_ROOT/bin:$PATH"' >> ~/.bashrc
echo 'eval "$(pyenv init -)"' >> ~/.bashrc

# Restart terminal or run
source ~/.bashrc

# Install Python 3.10.11
pyenv install 3.10.11
```

---

### Step 2: Set Local Python Version

```bash
# Navigate to project directory
cd path/to/project5

# Set local Python version (creates .python-version file)
pyenv local 3.10.11

# Verify Python version
python --version
# Output: Python 3.10.11
```

---

### Step 3: Create Virtual Environment

```bash
# Create virtual environment
python -m venv venv
```

#### Activate Virtual Environment

**Windows (PowerShell):**
```powershell
.\venv\Scripts\Activate.ps1
```

**Windows (Command Prompt):**
```cmd
.\venv\Scripts\activate.bat
```

**Linux / macOS:**
```bash
source venv/bin/activate
```

---

### Step 4: Install Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

**requirements.txt contents:**
```
streamlit>=1.28.0
python-dotenv>=1.0.0
chromadb>=0.4.0
openai>=1.0.0
sentence-transformers>=2.2.0
```

---

### Step 5: Get Groq API Key (Free)

1. Go to [https://console.groq.com/keys](https://console.groq.com/keys)
2. Sign up / Log in (free, no credit card required)
3. Click "Create API Key"
4. Copy the key (starts with `gsk_`)

---

### Step 6: Configure Environment

```bash
# Copy example env file
copy .env.example .env    # Windows
cp .env.example .env      # Linux/macOS

# Edit .env and add your API key
GROQ_API_KEY=gsk_your_actual_key_here
```

---

## Running the Application

### Basic Execution

```bash
streamlit run app.py
```

The application will open in your browser at `http://localhost:8501`

### Usage

1. Paste email content in the text area (full email or just body)
2. Click "Analyze"
3. View classification, confidence, risk level, and indicators

---

## Configuration

All settings can be adjusted in `config.py`:

```python
# Groq API Key
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")

# Model Selection
DEFAULT_MODEL = "llama-3.3-70b-versatile"

AVAILABLE_MODELS = {
    "llama-3.3-70b-versatile": "Llama 3.3 70B (Best)",
    "llama-3.1-8b-instant": "Llama 3.1 8B (Fast)",
    "mixtral-8x7b-32768": "Mixtral 8x7B",
}

# Cache Configuration
SIMILARITY_THRESHOLD = 0.90  # 90% similarity = cache hit
CHROMA_DB_PATH = "./chroma_db"
```

---

## How It Works

### Detection Pipeline

```
┌─────────────────────┐
│  User Pastes Email  │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────────────────────┐
│        Normalize Text               │
│   (lowercase, remove whitespace)    │
└──────────┬──────────────────────────┘
           │
           ▼
┌─────────────────────────────────────┐
│     Generate Embedding              │
│  (sentence-transformers, local)     │
└──────────┬──────────────────────────┘
           │
           ▼
┌─────────────────────────────────────┐
│      ChromaDB Vector Search         │
│    (cosine similarity >= 90%)       │
└──────────┬──────────────────────────┘
           │
     ┌─────┴─────┐
     │           │
 [CACHE HIT]  [CACHE MISS]
     │           │
     ▼           ▼
┌─────────┐  ┌─────────────────────────┐
│ Return  │  │   Groq LLM Analysis     │
│ Cached  │  │  (Llama 3.3 70B)        │
│ Result  │  │                         │
└─────────┘  └────────────┬────────────┘
                          │
                          ▼
             ┌─────────────────────────┐
             │  Store in ChromaDB      │
             │  (for future lookups)   │
             └────────────┬────────────┘
                          │
                          ▼
             ┌─────────────────────────┐
             │   Return Structured     │
             │       Result            │
             └─────────────────────────┘
```

### Semantic Cache Persistence

The cache uses ChromaDB with `PersistentClient`, which stores data in the `./chroma_db/` folder:

```
chroma_db/
├── chroma.sqlite3      # Metadata and document storage
└── ...                 # Vector index files
```

**Key properties:**
- Data persists across application restarts
- Same semantic input → Same output (deterministic)
- Similarity threshold of 90% handles minor text variations
- Local embeddings (no external API needed for cache)

### Phishing Detection Indicators

The LLM analyzes emails for these red flags:

| Indicator | Description |
|-----------|-------------|
| Urgency/Pressure | "Act now!", "Account suspended in 24h" |
| Suspicious URLs | Misspelled domains (paypa1.com, amaz0n.com) |
| Credential Requests | Asking for passwords, SSN, credit cards |
| Generic Greetings | "Dear Customer" instead of your name |
| Grammar Errors | Unusual mistakes for claimed sender |
| Fear/Threats | "Your account will be closed" |
| Too-Good-To-Be-True | Lottery wins, unexpected inheritance |
| Sender Mismatch | Claims bank but uses gmail address |

---

## Test Emails

Sample emails are provided in `test_emails/` folder:

### Phishing Samples (10)

| File | Type |
|------|------|
| `01_paypal_suspended.txt` | Account suspension scam |
| `02_bank_suspicious_activity.txt` | Fake fraud alert |
| `03_amazon_order_scam.txt` | Order you didn't place |
| `04_netflix_payment_failed.txt` | Payment method scam |
| `05_microsoft_password_expiry.txt` | Credential harvesting |
| `06_irs_tax_refund.txt` | Government impersonation |
| `07_lottery_winner.txt` | Prize/lottery scam |
| `08_ceo_wire_transfer.txt` | Business email compromise |
| `09_fedex_delivery_notification.txt` | Delivery fee scam |
| `10_google_doc_shared.txt` | Fake document sharing |

### Legitimate Samples (10)

| File | Type |
|------|------|
| `01_meeting_invite.txt` | Work meeting request |
| `02_newsletter.txt` | Tech news subscription |
| `03_order_confirmation.txt` | Real Amazon order |
| `04_friend_personal.txt` | Personal email from friend |
| `05_job_application_response.txt` | Interview invitation |
| `06_bank_statement.txt` | Monthly statement notification |
| `07_shipping_notification.txt` | Real UPS tracking |
| `08_team_collaboration.txt` | Work project update |
| `09_event_invitation.txt` | Alumni event invite |
| `10_customer_service.txt` | Support ticket response |

---

## Troubleshooting

### "Groq API key not configured"

1. Verify `.env` file exists in project folder
2. Check key format: `GROQ_API_KEY=gsk_xxxxx`
3. No quotes around the key value
4. Restart the application after changing `.env`

### Slow first analysis

First run downloads the embedding model (~90MB). Subsequent runs use cached model.

```bash
# Model cached at:
# Windows: C:\Users\<user>\.cache\torch\sentence_transformers
# Linux: ~/.cache/torch/sentence_transformers
```

### ChromaDB errors

Delete the cache folder and restart:

```bash
rm -rf chroma_db/    # Linux/macOS
rmdir /s chroma_db   # Windows
```

### Rate limit errors from Groq

Groq free tier allows 30 requests/minute. Wait and retry, or reduce request frequency.

---

## API Reference

### Groq Models Available

| Model | Context | Speed | Quality |
|-------|---------|-------|---------|
| `llama-3.3-70b-versatile` | 128K | Medium | Best |
| `llama-3.1-8b-instant` | 128K | Fastest | Good |
| `mixtral-8x7b-32768` | 32K | Fast | Good |

### Output Schema

```json
{
    "classification": "PHISHING | LEGITIMATE | SUSPICIOUS",
    "confidence": 0-100,
    "risk_level": "HIGH | MEDIUM | LOW",
    "indicators": [
        {
            "type": "indicator type",
            "detail": "specific finding"
        }
    ],
    "summary": "2-3 sentence explanation"
}
```

---

## Research References

- **LLM for Phishing Detection**: [ChatSpamDetector - GPT-4 achieves 99.7% accuracy](https://arxiv.org/html/2402.18093v1)
- **Prompt Engineering for Detection**: [SMU SPIE Research Paper](https://s2.smu.edu/~eclarson/pubs/2025_SPIE_Phishing.pdf)
- **Semantic Caching**: [GPTCache - Semantic cache for LLMs](https://github.com/zilliztech/GPTCache)
- **Sentence Transformers**: [all-MiniLM-L6-v2 Model](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2)
- **Groq LPU**: [Fast Inference Documentation](https://groq.com/groqcloud)

---

## License

This project is for educational and research purposes.

---

## Acknowledgments

- Groq team for fast, free LLM inference
- ChromaDB for simple vector storage
- Sentence Transformers for local embeddings
- Streamlit for rapid web UI development
