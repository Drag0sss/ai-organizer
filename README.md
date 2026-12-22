# AI Smart Organizer

An automated, real-time document classification and organization pipeline powered by **Google Gemini 2.5 Flash**, **OpenCV**, **EasyOCR**, and **PyMuPDF**.

AI Smart Organizer watches a target directory for incoming files (or batch-organizes existing ones), processes PDFs, Word documents, images/screenshots, and plain-text/source files, classifies each document into a predefined business or technical category, and moves it safely into its corresponding folder.

---

## Overview

Handling mixed incoming documents (invoices, contracts, CVs, technical documentation, meeting notes, source code, and screenshots) manually is slow and error-prone. This project implements a modular **Intelligent Document Processing (IDP)** pipeline with two execution modes:

1. **Standalone Desktop Application** (`Python` + `Flet` + `Watchdog`): A desktop UI to select any local folder, monitor incoming files in real time, batch-organize existing files on demand, and inspect live classification logs with latency timings.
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
        DOCX["DocxProcessor<br/>(OpenXML ZIP/XML)"]
        IMG["ImageProcessor<br/>(OpenCV + EasyOCR Fallback)"]
        TXT["TextProcessor<br/>(UTF-8 Reader)"]
    end

    CTRL --> PDF
    CTRL --> DOCX
    CTRL --> IMG
    CTRL --> TXT

    CLS["AIClassifier<br/>(Gemini 2.5 Flash Vision + Text)"]
    PDF --> CLS
    DOCX --> CLS
    IMG -- "Resized JPEG / OCR Fallback" --> CLS
    TXT --> CLS

    CLS --> MOVE["Collision-Safe File Routing<br/>(/Invoice, /Contract, /Resume_CV, ...)"]
```

---

## Key Engineering Highlights

- **Extensible Strategy Pattern (`FileProcessor` ABC)**: All format-specific extractors implement a common `extract_text(file_path: str) -> str` interface orchestrated by `DocumentController`. Supporting a new format only requires registering a new processor class.
- **Low-Latency Multimodal Image Pipeline with Local OCR Fallback**:
  - Incoming images are decoded via `numpy.frombuffer` + `cv2.imdecode` (safely supporting Unicode/non-ASCII file paths on Windows), downscaled to `max_dim=1280` with `cv2.INTER_AREA`, JPEG-compressed, and classified directly via **Gemini 2.5 Flash Multimodal Vision** in **~1–2 seconds** (compared to ~40–50s running local EasyOCR on CPU).
  - If the vision API call fails, `DocumentController` automatically falls back to lazy-loaded, bilingual **EasyOCR (`en` + `ro`)** with GPU auto-detection and grayscale downscaling.
- **Deterministic, Low-Latency LLM Guardrails**:
  - Configured with `temperature=0.0` and `thinking_budget=0` for fast, repeatable single-label document routing.
  - Fast-path validation routes empty or near-empty inputs (`< 15` characters) directly to `Unclassified` without wasting tokens, while a multi-keyword resume heuristic handles clear CVs before calling the API.
  - Response normalization and strict allowlist matching guarantee unexpected LLM outputs never create arbitrary directories.
- **Zero-Dependency `.docx` Extraction**: `DocxProcessor` parses Word OpenXML (`word/document.xml`) directly using Python's standard `zipfile` and `xml.etree.ElementTree` modules with full UTF-8/diacritic support.
- **Resilient Filesystem Handling**:
  - Adaptive write-stability polling (`_wait_for_file_ready` in Watchdog and `awaitWriteFinish` in Chokidar) prevents reading partially written large files while avoiding unnecessary delays.
  - Non-recursive watching (`depth: 0` / `recursive=False`) prevents infinite re-trigger loops when moving files into category subdirectories.
  - Filename collisions are resolved safely by prepending a millisecond timestamp rather than overwriting existing files.

---

## Supported Formats & Categories

### Input Formats

| File Type | Extensions | Extraction / Processing Engine |
| :--- | :--- | :--- |
| **PDF Documents** | `.pdf` | PyMuPDF (`fitz`) |
| **Word Documents** | `.docx` | Standard-library OpenXML (`zipfile` + `ElementTree`) |
| **Images / Scans** | `.png`, `.jpg`, `.jpeg` | OpenCV preprocessing + Gemini 2.5 Flash Vision (EasyOCR `en`/`ro` fallback) |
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

- **AI & Multimodal Vision**: Google GenAI SDK (`google-genai`), Gemini 2.5 Flash
- **Document & Image Processing**: PyMuPDF (`fitz`), OpenCV (`opencv-python-headless`), EasyOCR, NumPy
- **Backend & API**: Python 3.10+, FastAPI, Uvicorn, Pydantic, Watchdog
- **Desktop Interface**: Flet (0.80+)
- **Event Watcher Service**: Node.js, Chokidar, Axios

---

## Project Structure

```text
ai-organizer/
├── ai-engine/
│   ├── processors/
│   │   ├── __init__.py
│   │   ├── base_processor.py       # Abstract FileProcessor interface
│   │   ├── docx_processor.py       # Zero-dependency OpenXML .docx extractor
│   │   ├── image_processor.py      # OpenCV resizer + lazy-loaded EasyOCR fallback
│   │   ├── pdf_processor.py        # PyMuPDF text extractor
│   │   └── text_processor.py       # Plain-text & source code reader
│   ├── services/
│   │   ├── __init__.py
│   │   ├── ai_classifier.py        # Gemini 2.5 Flash (vision + text) + guardrails
│   │   └── file_monitor.py         # Watchdog monitor, batch organizer & file router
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

- **Python 3.10 – 3.12** (Python 3.12 recommended for `torch` / `easyocr` compatibility)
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
2. Drop PDFs, `.docx` files, images, or text/code files into the selected folder — or click **Organize Existing** to batch-process files already in the directory.
3. Track real-time extraction, classification, and latency in the **Activity Log**; organized files are placed under `ai-engine/organized_files/<Category>/`.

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
- **`POST /analyze`** — Extracts content from a local file path and returns its category:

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
- **Additional Office Processors**: Add `.xlsx` (`openpyxl`) and `.pptx` extraction processors.
- **Privacy-First Local LLM Option**: Add an optional Ollama backend for processing sensitive legal or financial documents entirely on-premise without external API calls.
- **Automated Testing & Containerization**: Add `pytest` unit/integration tests with mocked OCR/LLM responses and a `docker-compose.yml` setup for one-command microservice deployment.
