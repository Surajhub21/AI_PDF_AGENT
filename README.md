# AI PDF Agent

An intelligent agentic system for PDF generation, processing, and manipulation using LangGraph, LLMs, and FastAPI.

## Features

- **PDF Generation**: Create professional documents (resumes, invoices, reports) from templates
- **PDF Processing**: Extract text, metadata, and images from existing PDFs
- **PDF Editing**: Add text, annotations, highlights, and other modifications
- **Agentic Workflow**: LangGraph-based agent for intelligent task orchestration
- **REST API**: FastAPI endpoints for all operations
- **File Management**: Create, delete, rename, and move files

## Project Structure

```
ai-pdf-agent/
├── app/
│   ├── agent/
│   │   ├── __init__.py
│   │   ├── graph.py          # LangGraph workflow definition
│   │   ├── state.py          # AgentState TypedDict
│   │   ├── tools.py          # All tool definitions
│   │   └── prompts.py        # System prompts for the LLM
│   │
│   ├── renderer/
│   │   ├── __init__.py
│   │   ├── html_generator.py # LLM → HTML/CSS
│   │   └── pdf_generator.py  # HTML → PDF via WeasyPrint
│   │
│   ├── templates/
│   │   ├── base.html         # Base layout with CSS variables
│   │   ├── resume.html       # Jinja2 resume template
│   │   ├── invoice.html      # Jinja2 invoice template
│   │   └── report.html       # Jinja2 report template
│   │
│   ├── file_manager/
│   │   ├── __init__.py
│   │   └── manager.py        # create/delete/rename/move files
│   │
│   ├── pdf_reader/
│   │   ├── __init__.py
│   │   └── reader.py         # PyMuPDF text extraction + edit
│   │
│   ├── api/
│   │   ├── __init__.py
│   │   ├── routes.py         # FastAPI route definitions
│   │   └── schemas.py        # Pydantic request/response models
│   │
│   └── main.py               # FastAPI app entry point
│
├── output/                   # Generated PDFs saved here
├── storage/                  # Uploaded/working PDFs
├── tests/
│   ├── test_tools.py
│   ├── test_renderer.py
│   └── test_api.py
│
├── requirements.txt
├── .env.example
└── README.md
```

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd ai-pdf-agent
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Set up environment variables:
```bash
cp .env.example .env
# Edit .env with your configuration
```

## Usage

### Starting the Server

```bash
python -m uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`

### API Documentation

Interactive API documentation is available at:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

### Example API Calls

#### Generate a Resume
```bash
curl -X POST "http://localhost:8000/api/generate/resume" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "John Doe",
    "email": "john@example.com",
    "phone": "+1-234-567-8900",
    "professional_summary": "Experienced software engineer...",
    "experience": [],
    "education": [],
    "skills": ["Python", "FastAPI", "Docker"]
  }'
```

#### Extract Text from PDF
```bash
curl -X POST "http://localhost:8000/api/extract/text" \
  -H "Content-Type: application/json" \
  -d '{
    "file_path": "/path/to/document.pdf",
    "extract_images": false
  }'
```

## Running Tests

```bash
pytest tests/
```

## Configuration

Edit `.env` file to configure:
- OpenAI API key
- Server host and port
- Output and storage directories
- PDF settings (page size, orientation)
- Agent timeout and iteration limits

## Dependencies

- **FastAPI**: Web framework
- **Pydantic**: Data validation
- **Jinja2**: Template rendering
- **LangGraph**: Agent workflow orchestration
- **LangChain**: LLM integration
- **PyMuPDF**: PDF text extraction and editing
- **WeasyPrint**: HTML to PDF conversion

## Development

### Adding New Templates

1. Create a new `.html` file in `app/templates/`
2. Extend `base.html` for consistent styling
3. Use Jinja2 syntax for dynamic content

### Adding New Tools

1. Define the tool in `app/agent/tools.py`
2. Add it to the `ToolRegistry`
3. Update the system prompt in `app/agent/prompts.py`

### Adding New API Endpoints

1. Create the request/response schema in `app/api/schemas.py`
2. Define the route in `app/api/routes.py`
3. Implement the business logic in appropriate modules

## Troubleshooting

### WeasyPrint Issues
WeasyPrint requires additional system dependencies. See: https://doc.courtbouillon.org/weasyprint/stable/first_steps/install.html

### PDF Generation Fails
Ensure all fonts and resources referenced in HTML are accessible and properly formatted.

## License

MIT

## Contact

For questions or issues, please open an issue on the repository.

