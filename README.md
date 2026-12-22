# AI Smart Organizer

An automated, real-time document classification and organization pipeline powered by **Google Gemini 2.5 Flash**, **EasyOCR**, and **PyMuPDF**.

AI Smart Organizer watches a target directory for incoming files, extracts textual content from PDFs, images, and text/source files, classifies each document into a predefined business or technical category, and moves it safely into its corresponding folder.

---

## Overview

Handling mixed incoming documents (invoices, contracts, CVs, technical documentation, meeting notes, source code, and screenshots) manually is slow and error-prone. This project implements a modular **Intelligent Document Processing (IDP)** pipeline with two execution modes:

1. **Standalone Desktop Application** (`Python` + `Flet` + `Watchdog`): A lightweight desktop UI to select any local folder, start/stop monitoring, and view live classification logs.
2. **Decoupled Event-Driven Service** (`Node.js` + `Chokidar` + `FastAPI`): A Node.js filesystem watcher that forwards newly written files over HTTP to a Python FastAPI classification service.

---

## Architecture

```mermaid
flowchart LR
    subgraph Desktop["Mode 1: Desktop App"]
        UI["Flet Desktop UI<br/>(ai-engine/main.py)"]
        WD["Watchdog Monitor<br/>(file_monitor.py)"]
        UI --> WD
    end

    subgraph Service["Mode 2: Microservice"]
        NW["Node.js Watcher<br/>(backend-node/index.js)"]
        API["FastAPI Server<br/>(ai-engine/api.py)"]
        NW -- "POST /analyze" --> API
    end

    CTRL["DocumentController<br/>(controller.py)"]
    WD --> CTRL
    API --> CTRL

    subgraph Extractors["Strategy Pattern: FileProcessor"]
        PDF["PDFProcessor<br/>(PyMuPDF)"]
        IMG["ImageProcessor<br/>(EasyOCR + OpenCV)"]
        TXT["TextProcessor<br/>(UTF-8 Reader)"]
    end

    CTRL --> PDF
    CTRL --> IMG
    CTRL --> TXT

    CLS["AIClassifier<br/>(Gemini 2.5 Flash + Guardrails)"]
    PDF --> CLS
    IMG --> CLS
    TXT --> CLS

    CLS --> MOVE["Collision-Safe File Routing<br/>(/Invoice, /Contract, /Resume_CV, ...)"]
```

---

## Key Engineering Highlights

- **Extensible Strategy Pattern (`FileProcessor` ABC)**: All format-specific extractors implement a common `extract_text(file_path: str) -> str` interface orchestrated by `DocumentController`. Supporting a new format (e.g., `.docx`, `.xlsx`) only requires registering a new processor.
- **Lazy-Loaded Bilingual OCR (`en` + `ro`)**: `ImageProcessor` initializes `easyocr.Reader(['en', 'ro'])` lazily on the first image request and shares a single instance across `.png`, `.jpg`, and `.jpeg` extensions to minimize startup time and memory footprint. Images are decoded via `numpy.frombuffer` + `cv2.imdecode` to properly support Unicode and non-ASCII file paths on Windows.
- **Hybrid Classification with Guardrails**:
  - Fast-path validation rejects empty or near-empty inputs (`< 15` characters) directly to `Unclassified` without wasting LLM tokens.
  - High-signal resume heuristic catches multi-keyword CV matches before invoking the API.
  - LLM prompts cap context to 3,000 characters, sanitize response formatting, and enforce strict matching against an explicit category allowlist so unexpected model outputs never create arbitrary folders.
- **Resilient Filesystem Handling**:
  - Write-stability debouncing (`awaitWriteFinish` in Chokidar and stability delays in Watchdog) prevents reading partially written large PDFs or images.
  - Non-recursive directory watching (`depth: 0` / `recursive=False`) prevents infinite re-trigger loops when moving files into category subdirectories.
  - Filename collisions are handled safely by prepending a millisecond timestamp rather than overwriting existing documents.

---

## Supported Formats & Categories

### Input Formats

| File Type | Extensions | Extraction Engine |
| :--- | :--- | :--- |
| **PDF Documents** | `.pdf` | PyMuPDF (`fitz`) |
| **Images / Scans** | `.png`, `.jpg`, `.jpeg` | EasyOCR (`en`, `ro`) + OpenCV |
| **Text & Source Code** | `.txt`, `.md`, `.py`, `.js`, `.ts`, `.json`, `.csv`, `.log`, `.c`, `.cpp`, `.h`, `.java`, `.html`, `.css`, `.sh`, `.sql`, `.xml`, `.yaml`, `.yml` | UTF-8 Stream Reader |
| **Other Formats** | Any unregistered extension | Routed to `Unsupported_Format` |

### Classification Taxonomy

| Category | Typical Documents |
| :--- | :--- |
| `Invoice` | Billing statements, receipts, financial invoices |
| `Contract` | Agreements, legal terms, service contracts |
| `Resume_CV` | Curricula vitae, professional resumes |
| `Documentation_Technical` | Specs, manuals, architecture notes, API guides |
| `Meeting_Minutes` | Meeting summaries, action items, call notes |
| `Source_Code` | Scripts, configuration files, program source code |
| `Unclassified` | Insufficient text, ambiguous content, or API fallback |

---

## Tech Stack

- **AI & NLP**: Google GenAI SDK (`google-genai`), Gemini 2.5 Flash
- **Document & Vision Processing**: PyMuPDF (`fitz`), EasyOCR, OpenCV (`opencv-python-headless`), NumPy
- **Backend & API**: Python 3.10+, FastAPI, Uvicorn, Pydantic, Watchdog
- **Desktop Interface**: Flet
- **Event Watcher Service**: Node.js, Chokidar, Axios

---

## Project Structure

```text
ai-organizer/
├── ai-engine/
│   ├── processors/
│   │   ├── __init__.py
│   │   ├── base_processor.py       # Abstract FileProcessor interface
│   │   ├── image_processor.py      # Lazy-loaded EasyOCR + OpenCV extractor
│   │   ├── pdf_processor.py        # PyMuPDF text extractor
│   │   └── text_processor.py       # Plain-text & source code reader
│   ├── services/
│   │   ├── __init__.py
│   │   ├── ai_classifier.py        # Gemini 2.5 Flash classifier + guardrails
│   │   └── file_monitor.py         # Watchdog filesystem monitor & router
│   ├── api.py                      # FastAPI REST service (POST /analyze, GET /health)
│   ├── controller.py               # DocumentController orchestrator
│   ├── main.py                     # Flet desktop application entry point
│   ├── test_gemini.py              # Quick Gemini API connectivity check
│   ├── requirements.txt            # Python dependencies
│   └── .env.example                # Environment variable template
├── backend-node/
│   ├── index.js                    # Chokidar watcher forwarding files to FastAPI
│   ├── package.json
│   └── package-lock.json
├── .gitignore
└── README.md
```

---

## Getting Started

### Prerequisites

- **Python 3.10+**
- **Node.js 18+** (only required for Mode 2: Microservice Watcher)
- A **Google Gemini API Key** ([Google AI Studio](https://aistudio.google.com/))

### 1. Clone & Configure Environment

```bash
git clone https://github.com/Drag0sss/ai-organizer.git
cd ai-organizer/ai-engine
```

Create a virtual environment and install dependencies:

```bash
python -m venv venv

# Windows (PowerShell)
.\venv\Scripts\Activate.ps1

# Linux / macOS
source venv/bin/activate

pip install -r requirements.txt
```

Configure your API key:

```bash
cp .env.example .env
```

Edit `ai-engine/.env`:

```env
GOOGLE_API_KEY=your_actual_gemini_api_key
```

Optionally verify Gemini connectivity:

```bash
python test_gemini.py
```

---

### 2. Run Mode 1 — Desktop Application (Flet)

From `ai-engine/`:

```bash
python main.py
```

1. Click **Select Folder** to choose any directory to monitor.
2. Drop PDFs, images, or text files into the selected folder.
3. Track real-time extraction and classification in the **Activity Log**; organized files are placed under `ai-engine/organized_files/<Category>/`.

---

### 3. Run Mode 2 — Microservice Pipeline (FastAPI + Node.js)

**Terminal 1 — Start the Python AI Engine API** (from `ai-engine/`):

```bash
uvicorn api:app --host 0.0.0.0 --port 8000
```

**Terminal 2 — Start the Node.js Watcher** (from `backend-node/`):

```bash
npm install
npm start
```

Drop files into the root `watch-folder/` directory (auto-created on startup). Classified files are automatically organized into `watch-folder/<Category>/`.

#### API Reference

- **`GET /health`** — Service health check (`{"status": "ok"}`).
- **`POST /analyze`** — Extracts text from a local file path and returns its category:

```bash
curl -X POST http://localhost:8000/analyze \
  -H "Content-Type: application/json" \
  -d '{"file_path": "/absolute/path/to/invoice.pdf"}'
```

Response:

```json
{
  "categorie": "Invoice"
}
```

---

## Roadmap

- **Structured LLM Outputs**: Return JSON payloads containing `category`, `confidence_score`, and extracted metadata (e.g., invoice date, vendor, contract parties) via Gemini structured output schemas.
- **Additional Document Processors**: Add native `.docx` (`python-docx`) and `.xlsx` (`openpyxl`) extraction processors.
- **Privacy-First Local LLM Option**: Add an optional Ollama backend for processing sensitive legal or financial documents entirely on-premise without external API calls.
- **Automated Testing & Containerization**: Add `pytest` unit/integration tests with mocked OCR/LLM responses and a `docker-compose.yml` setup for one-command microservice deployment.
