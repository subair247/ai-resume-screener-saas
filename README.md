# AI Resume Screener SaaS

An enterprise-grade, full-stack AI recruitment platform designed to automate candidate shortlisting, evidence-based hybrid resume ranking, section-wise skill gap analysis, targeted technical interview generation, and recruiter email notifications.

---

## 🌐 System Architecture

```mermaid
graph TD
    %% Client Layer
    User[Recruiter / User] -->|HTTPS / Streamlit UI| Frontend[Streamlit Frontend Client]

    %% API Gateway & Load Balancer
    Frontend -->|REST API Requests / JSON| Gateway[Render Edge / API Gateway]

    %% Backend Services Layer
    Gateway -->|FastAPI Application| Backend[FastAPI Backend Server]

    %% Core Processing & AI Pipeline
    subgraph Backend Processing
        Backend -->|Extract Text| Parser[PDF/DOCX Parser Engine]
        Backend -->|Cosine Similarity - IndexFlatIP| NLP[NLP & FAISS Vector Pipeline]
        Backend -->|Deterministic JSON Rubric & Q&A| LLM[Google Gemini 2.5 Flash Engine]
        Backend -->|Transactional Dispatch| Email[Email Notification Service]
    end

    %% Storage & External Services
    Backend -->|IPv4 Session Pooler / SQLAlchemy| DB[(Supabase PostgreSQL Database)]
    LLM -->|External HTTPS Call| Gemini[Google Gemini Cloud API]
    Email -->|API / TLS Auth| MailProvider[Brevo / SMTP Mail Server]
```

---

### 📋 Architecture Components Breakdown

1. **Client Layer (`Streamlit` & `Plotly`):**
   - Reactive recruiter dashboard supporting bulk resume uploads, multi-candidate side-by-side section comparisons, individual candidate speedometers, gap analysis, and CSV report exports.
2. **Application & Business Logic Layer (`FastAPI`):**
   - High-performance REST backend managing authentication, job creation, batch resume ingestion, candidate screening, and cold-start FAISS index synchronization.
3. **Hybrid AI & NLP Scoring Engine (`FAISS`, `scikit-learn`, `spaCy` & `Gemini 2.5 Flash`):**
   - **Lexical Vector Retrieval:** Extracts text from PDF/DOCX files, generates L2-normalized 384-dimensional lexical vectors via `scikit-learn`'s `HashingVectorizer` (unigrams and bigrams), and computes Cosine Similarity using `FAISS IndexFlatIP`.
   - **Deterministic LLM Rubric:** Evaluates resumes against job descriptions in strict JSON mode (`temperature=0.0`) to produce reproducible, evidence-backed section scores (**40% Skills, 25% Projects, 25% Experience, 10% Summary**), blended with lexical vector similarity (**30% FAISS + 70% AI Rubric**).
   - **Interview Generator:** Uses Gemini (`temperature=0.4`) to craft targeted technical interview questions based on candidate project history and missing skills.
4. **Data Persistence Layer (`Supabase PostgreSQL` & `SQLAlchemy`):**
   - Permanent managed PostgreSQL database hosted on Supabase, connected via the IPv4 **Session Pooler** for reliable cloud compatibility with Render.
5. **Notification Layer (`Brevo API` / `SMTP`):**
   - Dispatches AI-generated interview question guides directly to hiring managers and recruiters.

---

## 🚀 Key Features

- **Bulk Resume Upload & Parsing:** Processes multiple PDF and DOCX resumes in batches, extracting structured candidate profiles across both technical and non-technical domains.
- **Hybrid ATS Scoring & Gap Analysis:** Combines FAISS cosine similarity with deterministic Gemini JSON rubric scoring to prevent score inflation, accurately distinguishing domain-aligned candidates from mismatched profiles across Skills, Projects, Experience, and Summary.
- **Interactive Multi-Candidate Analytics:** Compares multiple uploaded candidates side-by-side with Plotly grouped bar charts, score tier breakdowns, individual candidate deep-dive speedometers, and one-click CSV exports.
- **AI-Powered Interview Question Generator:** Dynamically generates tailored technical and behavioral interview questions grounded in each candidate's actual resume and job gaps.
- **Automated Recruiter Notifications:** Sends structured interview guides directly to hiring managers via transactional email.

---

## 🛠️ Tech Stack

- **Frontend:** Streamlit, Plotly, Pandas
- **Backend:** FastAPI, Python, Uvicorn
- **Database & ORM:** Supabase PostgreSQL, SQLAlchemy, Pydantic v2
- **AI & NLP:** Google Gemini API (`gemini-2.5-flash`), FAISS (`IndexFlatIP`), scikit-learn (`HashingVectorizer`), NumPy, spaCy, `pdfplumber`, `python-docx`
- **Notifications:** Brevo API / Python `smtplib`

---

## 💡 Engineering Challenges & Solutions

### 1. Eliminating Score Inflation with a Calibrated Hybrid Scoring Pipeline
- **The Issue:** Relying on raw unnormalized FAISS L2 distance (`1 / (1 + distance)`) compressed dissimilar resumes into artificially high scores, causing unrelated profiles (e.g., non-technical MBA resumes screened against AI/ML roles) to score near `100%`.
- **The Solution:** Replaced `IndexFlatL2` with L2-normalized `IndexFlatIP` paired with 384-dim lexical vectors (`HashingVectorizer`) for true Cosine Similarity, and built a hybrid scoring engine blending **30% calibrated lexical similarity** with **70% deterministic Gemini JSON-mode rubric scoring** (`temperature=0.0`), computing overall scores via fixed weights (`40% Skills, 25% Projects, 25% Experience, 10% Summary`).

### 2. Migrating to Permanent Supabase Storage & Cold-Start FAISS Resilience
- **The Issue:** Render's free-tier PostgreSQL databases expire after 30 days—triggering `OperationalError: could not translate host name` crashes—while free-tier container restarts wiped the in-memory FAISS index.
- **The Solution:** Migrated persistent storage to **Supabase PostgreSQL** using the **IPv4 Session Pooler** (`pooler.supabase.com:5432`) with percent-encoded credentials, and added automatic startup/on-demand FAISS index rebuilding directly from PostgreSQL records.

### 3. Replacing Static Single-Candidate Charts with Dynamic Multi-Candidate Analytics
- **The Issue:** The screening dashboard previously derived section scores mathematically from only the top candidate (`df.iloc[0]`), hiding multi-resume comparisons.
- **The Solution:** Connected the frontend directly to real backend section scores and built a grouped Plotly comparison chart for multi-candidate batches alongside a candidate selector dropdown for individual speedometer and competency deep-dives.

### 4. Overcoming Render Free Tier 512MB RAM Limits
- **The Issue:** Heavy ML libraries like PyTorch and `sentence-transformers` exceeded Render's 512MB RAM ceiling during startup, triggering `Out of Memory (OOM)` crashes.
- **The Solution:** Replaced heavy neural embedding models with a stateless, 384-dimensional lexical embedding pipeline (`scikit-learn` `HashingVectorizer` over unigrams and bigrams) requiring zero model downloads, alongside lazy-loading and garbage collection tuning to stay comfortably within the 512MB limit.

### 5. Pydantic v2 Strict Validation & Environment Configuration
- **The Issue:** Adding mail and API configuration keys to `.env` caused Pydantic v2 `extra_forbidden` startup errors.
- **The Solution:** Declared required settings explicitly in `config.py` and configured `extra = "ignore"` for resilient environment loading across local and cloud deployments.

### 6. Candidate Deduplication, Collision-Safe Emails & Report Exports
- **The Issue:** Re-uploaded candidates created duplicate analytics rows, resumes missing an email address collided under generic `@domain.com` fallbacks, and markdown table exports (`tabulate`) caused cloud dependency errors.
- **The Solution:** Replaced generic email fallbacks with deterministic SHA-1 content-hashed placeholders (`noemail-<hash>@local.invalid`) to prevent false candidate merges, added case-insensitive email deduplication (`drop_duplicates`) with FAISS vector upserts, and switched exports to clean UTF-8 CSV handlers.

---

## ⚙️ Installation & Local Setup

1. **Clone the Repository:**
   ```bash
   git clone https://github.com/subair247/ai-resume-screener.git
   cd ai-resume-screener
   ```

2. **Configure the Environment:**
   Create a `.env` file in the root directory and add your credentials:
   ```env
   PROJECT_NAME="AI Resume Screener"
   DATABASE_URL="postgresql://postgres.<project-ref>:<encoded-password>@aws-0-<region>.pooler.supabase.com:5432/postgres"
   SECRET_KEY="your-super-secret-key"
   ALGORITHM="HS256"
   ACCESS_TOKEN_EXPIRE_MINUTES=30
   GEMINI_API_KEY="your-gemini-api-key"
   BREVO_API_KEY="your-brevo-api-key"
   DEFAULT_SENDER_EMAIL="your-verified-sender@example.com"
   ```

3. **Run the Backend Server:**
   ```bash
   uvicorn backend.app.main:app --reload
   ```

4. **Launch the Frontend:**
   ```bash
   streamlit run frontend/app.py
   ```

---

## 🚀 Live Production Deployment
- **Backend API (Render):** Hosted on Render at (https://ai-resume-screener-saas.onrender.com)
- **Database (Supabase):** Managed PostgreSQL instance connected via IPv4 Session Pooler.
- **Frontend UI (Streamlit Cloud):** Hosted on Streamlit Community Cloud, communicating with the FastAPI REST backend.