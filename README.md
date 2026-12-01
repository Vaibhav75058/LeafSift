# 🌿 LeafSift

### AI-Powered Multimodal Document Intelligence & Structured Data Extraction
## 🌐 Live Demo

[![Launch LeafSift](https://img.shields.io/badge/Launch-LeafSift-245C43?style=for-the-badge&logo=streamlit&logoColor=white)](https://leafsift.streamlit.app/)

**Live Application:** https://leafsift.streamlit.app/
**Upload. Understand. Extract.**

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-Web%20Application-FF4B4B?logo=streamlit&logoColor=white)
![Gemini](https://img.shields.io/badge/Google-Gemini%20AI-4285F4?logo=google&logoColor=white)
![Pydantic](https://img.shields.io/badge/Pydantic-Validation-E92063)
![Pandas](https://img.shields.io/badge/Pandas-Data%20Processing-150458?logo=pandas)
![Version](https://img.shields.io/badge/Version-1.0.0-245C43)

## 📖 Overview

LeafSift is an AI-powered multimodal document intelligence platform designed to transform unstructured documents into meaningful insights and structured, exportable data.

It enables users to interact with documents using natural language, generate intelligent summaries, extract specific information, analyze invoices, reconstruct tables, and compare multiple documents through a unified web application.

Powered by Google Gemini AI and built with Python and Streamlit, LeafSift simplifies document-intensive workflows without requiring users to manually read and process every document.

## 🎯 Problem Statement

Organizations, researchers, students, and professionals frequently work with large volumes of documents containing valuable information.

Manually reviewing these documents, identifying important details, comparing information, and converting unstructured content into spreadsheets can be time-consuming and error-prone.

LeafSift addresses this problem by combining multimodal AI, structured data extraction, document validation, and automated reporting within a single platform.

## ✨ Key Features

| Feature | Description |
|---|---|
| Document Manager | Upload, preview, manage, and organize multiple documents. |
| Document Chat | Ask natural-language questions about uploaded documents. |
| Conversational Memory | Maintain contextual conversations across multiple questions. |
| Source References | View supporting evidence and document references for AI-generated answers. |
| AI Summarizer | Generate executive summaries, research summaries, study notes, key takeaways, and action items. |
| Structured Data Extraction | Convert unstructured document content into structured information. |
| Custom Field Extraction | Define specific fields to extract from a document. |
| Invoice Analyzer | Extract invoice details, line items, taxes, and totals with arithmetic validation. |
| Table Extraction | Extract document tables into structured rows and columns. |
| Multi-Document Comparison | Identify similarities, differences, conflicts, and missing information. |
| Export Center | Download processed results in supported export formats. |
| Workspace Analytics | Monitor AI response times, token consumption, and operation statistics. |

## 💼 Real-World Use Cases

### Business and Finance

- Extract invoice details and transaction information.
- Convert invoice line items into Excel spreadsheets.
- Identify arithmetic discrepancies in financial documents.
- Reduce repetitive manual data entry.

### Human Resources

- Compare employment offer letters.
- Extract salary, joining date, probation period, and notice period.
- Identify differences between employment documents.

### Education and Research

- Generate study notes from academic documents.
- Ask questions about research papers.
- Extract important findings and key takeaways.
- Compare information across multiple sources.

### Document Administration

- Extract structured information from forms and reports.
- Convert document tables into reusable datasets.
- Identify conflicting or missing information across documents.

## 📂 Supported File Formats

LeafSift supports 12 file extensions across multiple document categories.

| Category | Supported Formats |
|---|---|
| PDF Documents | PDF |
| Images | JPG, JPEG, PNG, WEBP |
| Word Documents | DOCX |
| Spreadsheets | XLSX, CSV |
| Presentations | PPTX |
| Text Documents | TXT |
| Additional Images | HEIC, GIF |

PDFs and supported images are processed using Gemini's multimodal capabilities. Office documents and text files are converted into suitable text representations, while HEIC and GIF images undergo image conversion.

## 🏗️ System Architecture

```mermaid
flowchart TD
    A[User] --> B[Streamlit Web Application]
    B --> C[Document Manager]
    C --> D[File Validation and Processing]
    D --> E[Gemini AI Integration]
    E --> F[Document Chat]
    E --> G[AI Summarization]
    E --> H[Structured Data Extraction]
    E --> I[Invoice and Table Analysis]
    E --> J[Document Comparison]
    F --> K[Response Processing]
    G --> K
    H --> K
    I --> K
    J --> K
    K --> L[Schema and Data Validation]
    L --> M[Results and Analytics]
    M --> N[Export Engine]
    N --> O[CSV / Excel / JSON / TXT]
```

## ⚙️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core application development |
| Google Gemini AI | Multimodal document understanding and generation |
| Google GenAI SDK | AI model integration |
| Streamlit | Interactive web application |
| Pydantic | Structured output and schema validation |
| Pandas | Data transformation and analytics |
| OpenPyXL | Excel generation and processing |
| Python-Docx | Word document processing |
| Python-PPTX | PowerPoint document processing |
| Pillow | Image processing |
| Pillow-HEIF | HEIC image support |
| Python-Dotenv | Environment variable management |
| Git and GitHub | Version control and source code hosting |

## 📁 Project Structure

```text
LeafSift/
│
├── app.py
├── README.md
├── requirements.txt
├── .env.example
├── .gitignore
│
├── .streamlit/
│   └── config.toml
│
├── assets/
│   ├── branding/
│   └── sample_documents/
│
├── core/
│   ├── gemini_client.py
│   ├── document_handler.py
│   ├── chat_engine.py
│   ├── chat_memory.py
│   ├── conversation_engine.py
│   ├── summarizer.py
│   ├── extractor.py
│   ├── custom_extractor.py
│   ├── invoice_extractor.py
│   ├── table_extractor.py
│   ├── comparison_engine.py
│   ├── export_engine.py
│   ├── export_manager.py
│   └── Feature-specific exporters
│
├── schemas/
│   └── Structured response schemas
│
├── ui/
│   ├── pages.py
│   ├── chat_page.py
│   ├── analytics_page.py
│   ├── components.py
│   ├── session.py
│   └── styles.py
│
├── utils/
│   └── Validation, security, processing and utilities
│
└── tests/
    └── Unit and integration tests
```

## 🚀 Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/Vaibhav75058/LeafSift.git
cd LeafSift
```

### 2. Create a virtual environment

Python 3.12 is recommended.

```bash
python -m venv .venv
```

Activate on macOS or Linux:

```bash
source .venv/bin/activate
```

Activate on Windows:

```bash
.venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Gemini API credentials

Create an API key using [Google AI Studio](https://aistudio.google.com/apikey).

Copy `.env.example` to a new file named `.env` and configure:

```env
GEMINI_API_KEY=your_gemini_api_key_here
GEMINI_MODEL=gemini-3.5-flash-lite
```

Use a Gemini model available to your API account that supports the required multimodal and structured output capabilities.

Never commit your actual API key to GitHub.

### 5. Launch the application

```bash
python -m streamlit run app.py
```

Open the local application in your browser:

```text
http://localhost:8501
```

## 🔄 Application Workflow

1. Upload one or more supported documents.
2. Enable consent for AI document processing.
3. Select the required document intelligence feature.
4. Choose the documents to analyze.
5. Submit a question or configure extraction requirements.
6. Review AI-generated results and validation information.
7. Export results in the required format.

## 📊 Export Capabilities

| Output | Available Formats |
|---|---|
| Document Information | CSV, Excel, JSON |
| Custom Fields | CSV, Excel, JSON |
| Invoice Analysis | CSV, Excel, JSON |
| Invoice Line Items | CSV |
| Individual Tables | CSV, Excel, JSON |
| Multiple Tables | Excel |
| Document Comparison | CSV, Excel, JSON |
| Summaries | TXT, CSV, Excel, JSON |
| Chat Responses | TXT, CSV, Excel, JSON |
| Conversations | TXT, CSV, Excel, JSON |

The export system provides 29 feature-format combinations across 10 export categories.

## 🧪 Testing and Validation

LeafSift includes unit tests and integration tests covering:

- Document loading and supported file formats.
- Structured AI response validation.
- Conversation memory and source references.
- Invoice arithmetic validation.
- Table structure validation.
- Multi-document comparison.
- Export generation.
- File validation and security controls.
- API error handling and retry behavior.
- Streamlit application navigation.

Selected tests can be executed using:

```bash
python -m tests.test_phase10
python -m tests.test_web_app
python -m tests.test_export_manager
python -m tests.test_universal_formats
```

Some integration tests require a valid Gemini API key and may consume API quota.

## 🔐 Security and Privacy

LeafSift incorporates several application-level safeguards:

- Environment-based API credential management.
- File type and file size validation.
- Filename and input validation.
- Session-level request limiting.
- Temporary document processing.
- AI processing consent.
- Controlled export generation.
- Spreadsheet formula injection protection.
- API error handling and retry mechanisms.

Uploaded documents selected for AI processing are transmitted to Google's Gemini API. Users should review the applicable data processing policies before submitting confidential information.

## 📏 Current Limits

| Parameter | Limit |
|---|---|
| Maximum documents per workspace | 5 |
| Maximum individual file size | 10 MB |
| Maximum combined document size | 20 MB |
| Maximum question length | 4,000 characters |
| Session-level request limit | 6 requests per minute |
| Maximum custom extraction fields | 30 |
| Maximum custom comparison criteria | 20 |

## ⚠️ Current Limitations

- AI-generated results may contain inaccuracies and should be independently reviewed.
- API availability, response times, and usage limits depend on the configured Gemini model.
- Complex document layouts may affect extraction accuracy.
- Source references are not equivalent to independently verified citations.
- Workspace data is session-based rather than permanently stored.
- Animated GIF processing uses the first frame.
- Session-level rate limiting does not provide a global API spending limit.
- Financial validation checks arithmetic consistency and does not constitute a financial audit.

## 🔮 Future Enhancements

- Retrieval-Augmented Generation (RAG).
- Vector database integration.
- Persistent document storage.
- User authentication and workspace management.
- Advanced OCR capabilities.
- Large-scale document processing.
- Global API usage and cost monitoring.
- REST API integration.
- Automated document classification.

## 🎓 Learning Outcomes

This project demonstrates practical experience in:

- Large Language Model integration.
- Multimodal AI application development.
- Prompt engineering.
- Structured JSON generation.
- Schema-based validation.
- Conversational context management.
- Modular Python architecture.
- Automated data extraction and reporting.
- API reliability and error handling.
- Interactive web application development.
- Software testing and version control.

## 👨‍💻 Developer

**Vaibhav Jha**

GitHub: [@Vaibhav75058](https://github.com/Vaibhav75058)

---

**LeafSift — Turning documents into actionable intelligence.**

Built with Python, Gemini AI, and Streamlit.
