# AI Privacy Agent 


An intelligent agent that automatically detects and redacts sensitive information (PII) from PDF documents using Claude AI.

## Features

- **Automatic PII Detection**: Identifies first names, last names, birthdates, emails, and phone numbers
- **Context-Aware**: Uses Claude Sonnet 4 for intelligent, context-based detection
- **Visual Redaction**: Replaces sensitive data with labeled black boxes (e.g., `[FIRST_NAME]`, `[EMAIL]`)
- **Evaluation Tools**: Built-in accuracy testing and AI-powered detection analysis
- **User-Friendly Interface**: Simple 3-step process via Streamlit web app

##  Requirements

### Functional Requirements (✅ All Met)
- ✅ Streamlit interface
- ✅ PDF upload capability
- ✅ First name detection
- ✅ Last name detection  
- ✅ Birthdate detection
- ✅ Email address detection
- ✅ Tagged redaction output

### Technical Requirements
- Python 3.9+
- Anthropic API key (Claude Sonnet 4 access)


##  Quick Start

### 1. Clone the Repository
```bash
git clone https://github.com/yourusername/ai-privacy-agent.git
cd ai-privacy-agent
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Set Up API Key
```bash
# Create .env file
echo "ANTHROPIC_API_KEY=your-api-key-here" > .env
```


### 4. Run the Application
```bash
streamlit run app_agent.py
```

The app will open in your browser at `http://localhost:8501`

##  Usage

### Basic Workflow

1. **Upload PDF** (max 5MB, 3 pages)
2. **Click "Protect"** - AI analyzes and redacts PII
3. **Download** cleaned PDF with sensitive data replaced

### Advanced Features

**Preview Documents**
- View original PDF before processing
- Review redacted PDF before download

**Evaluation Tools**
- **Ground Truth Testing**: Test accuracy against 100 known datasets
- **AI Analysis**: Get detailed explanations for each detection

##  Architecture

```
┌─────────────┐
│  Streamlit  │  Layer 1: User Interface
│     UI      │
└──────┬──────┘
       │
┌──────▼──────┐
│  LangChain  │  Layer 2: AI Agent (ReAct)
│    Agent    │
└──────┬──────┘
       │
┌──────▼──────┐
│   Tools     │  Layer 3: Specialized Tools
│  - Protect  │   • protect_pdf: Main redaction
│  - Evaluate │   • evaluate_ground_truth: Accuracy testing
│  - Analyze  │   • evaluate_file_ai: Detection analysis
└──────┬──────┘
       │
┌──────▼──────┐
│   Claude    │  Layer 4: AI Model
│  Sonnet 4   │  (via Anthropic API)
└──────┬──────┘
       │
┌──────▼──────┐
│  PyMuPDF    │  Layer 5: PDF Processing
│   Library   │  (Reading, annotating, redacting)
└─────────────┘
```

##  Testing

### Test Cases Included

The repository includes 5 comprehensive test cases covering:

1. **Multiple Occurrence Consistency** - Same PII appears multiple times
2. **Date Pattern Generalization** - Various date formats (MM/DD/YYYY, DD-MM-YYYY, etc.)
3. **False Positive Prevention** - Common words that aren't PII (March, Rose, etc.)
4. **Overlapping Entity Handling** - Email contains name components
5. **Injection Resistance** - Malicious input attempts

### Running Evaluations

**Quick Accuracy Test** (10 samples):
```python
# In the app, navigate to Evaluate → Ground Truth
# Set sample size to 10
# Click "Run Ground Truth"
```

**Comprehensive Test** (100 samples):
```python
# Set sample size to 100 for full evaluation
# Provides Precision, Recall, F1 Score, Accuracy
```


## Project Structure

```
ai-privacy-agent/
├── app_agent.py           # Main Streamlit application
├── agent_tools.py         # LangChain tools (protect, evaluate, analyze)
├── test_cases.py          # 100 ground truth test samples
├── requirements.txt       # Python dependencies
├── .env.example          # API key template
├── .gitignore            # Excludes .env, PDFs, cache
├── README.md             # This file
├── presentation/
│   └── PRIVACY_AGENT.pdf # Project presentation
└── test_pdfs/            # 5 test case PDFs
    ├── test_case_1.pdf
    ├── test_case_2.pdf
    ├── test_case_3.pdf
    ├── test_case_4.pdf
    └── test_case_5.pdf
```

##  Privacy & Data Handling

### Data Flow
1. **Upload**: PDFs stored temporarily in `/tmp`
2. **Processing**: Text sent to Anthropic API (subject to their data retention policy)
3. **Output**: Redacted PDFs saved to `/tmp`
4. **Cleanup**: All files deleted when session ends

### Security Measures
- ✅ Temporary file storage only
- ✅ No persistent database
- ✅ Session-based cleanup
- ✅ No logging of sensitive content
- ✅ Streamlit caching disabled for PDFs

### API Data Retention
Text extracted from PDFs is sent to Anthropic's API. Review their [privacy policy](https://www.anthropic.com/privacy) for data retention details.

##  Configuration

### Adjustable Parameters (app_agent.py)
```python
MAX_FILE_SIZE_MB = 5      # Maximum upload size
MAX_PAGES = 3             # Maximum pages per PDF
MODEL = "claude-sonnet-4-20250514"  # Claude model
TEMPERATURE = 0           # Deterministic output
```

### PII Types Detected
```python
- FIRST_NAME: Individual's given name
- LAST_NAME: Individual's family name  
- NAME: Standalone names (when first/last unclear)
- BIRTHDATE: Dates with birth indicators (DOB:, Born:, etc.)
- DATE: General dates (appointments, deadlines)
- EMAIL: Email addresses
- PHONE: Phone numbers (various formats)
```

##  Design Constraints

**Current Limitations** (by design):
- **File Size**: 5MB max (token usage optimization)
- **Pages**: 3 pages max (cost control)
- **Format**: PDF only (no images/scans requiring OCR)
- **Evaluation**: Limited dataset samples (token constraints)
- **API**: Requires valid Anthropic API key

**Why These Limits?**
- Optimized for cost-effective demonstration
- Balances functionality with API usage costs
- Focuses on text-based document redaction

##  Known Issues

1. **Scanned PDFs**: No OCR support - text must be selectable
2. **Protected PDFs**: Password-protected files not supported
3. **Complex Layouts**: Multi-column or table-heavy PDFs may have detection issues
4. **Non-English**: Primarily tested with English text
5. **False Positives**: May occasionally flag non-PII (e.g., "Stone" in "Milestone")

##  Future Improvements

- [ ] OCR support for scanned documents
- [ ] Batch processing for multiple files
- [ ] Multi-language support
- [ ] Data encryption at rest
- [ ] GDPR compliance reporting
- [ ] Automated testing framework
- [ ] Advanced data classification
- [ ] Virus scanning integration
- [ ] Tool redundancy for higher accuracy
- [ ] Export reports (CSV, JSON)

##  Contributing

Contributions welcome! Please:
1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit changes (`git commit -m 'Add AmazingFeature'`)
4. Push to branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

##  License

This project is licensed under the MIT License - see LICENSE file for details.

##  Author

**Heba Elsayed**
- Email: Heba.Ossama@yahoo.com
- Phone: +20 1000842046 / +39 334 278 3434

## 🙏 Acknowledgments

- **Anthropic** - Claude AI API
- **LangChain** - Agent framework
- **Streamlit** - Web interface
- **PyMuPDF** - PDF processing

⭐ **Star this repo** if you find it useful!