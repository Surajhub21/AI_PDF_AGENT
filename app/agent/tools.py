from langchain_core.tools import tool
from app.renderer.html_generator import HTMLGenerator
from app.renderer.pdf_generator import PDFGenerator
from app.pdf_reader.reader import PDFReader
from app.file_manager.manager import FileManager

html_gen = HTMLGenerator()
pdf_gen = PDFGenerator()
pdf_reader = PDFReader()
file_mgr = FileManager()

@tool
def create_pdf(prompt: str, filename: str = "output.pdf") -> str:
    """
    Generate a professional PDF from a natural language description.
    Use this when the user wants to CREATE a new document.
    Returns the path to the saved PDF.
    """
    result = html_gen.generate(prompt)
    if not result.get("html"):
        return f"Error: LLM did not produce HTML. Reasoning: {result.get('reasoning')}"

    output_path = pdf_gen.from_html_string(result["html"], filename)
    return f"PDF created: {output_path}"

@tool
def read_pdf(filepath: str) -> str:
    """
    Read and extract all text from an existing PDF file.
    Use this when the user wants to READ or INSPECT a PDF.
    Returns extracted text with page markers.
    """
    try:
        return pdf_reader.extract_text(filepath)
    except Exception as e:
        return f"Error reading PDF: {e}"

@tool
def edit_pdf(filepath: str, edit_instruction: str, output_filename: str = "edited.pdf") -> str:
    """
    Modify an existing PDF by:
    1. Extracting its text
    2. Applying edits via LLM
    3. Regenerating a new PDF

    Use this when the user wants to CHANGE, REPLACE, or DELETE content.
    """
    # Step 1: Extract
    extracted = pdf_reader.extract_text(filepath)

    # Step 2: Ask LLM to apply edits and produce new HTML
    edit_prompt = f"""
    Here is the extracted text from an existing PDF:

    {extracted}

    Instruction: {edit_instruction}

    Please apply the instruction to the content and return a complete, beautifully formatted HTML document
    representing the updated content. Return JSON with key "html" containing the full HTML.
    """
    result = html_gen.generate(edit_prompt)
    if not result.get("html"):
        return "Error: Could not generate updated HTML"

    # Step 3: Regenerate
    output_path = pdf_gen.from_html_string(result["html"], output_filename)
    return f"Edited PDF saved to: {output_path}"

@tool
def delete_file(filename: str) -> str:
    """Delete a file by name. Use when user wants to remove a document."""
    return file_mgr.delete_file(filename)

@tool
def rename_file(old_name: str, new_name: str) -> str:
    """Rename a file. Use when user wants to change a filename."""
    return file_mgr.rename_file(old_name, new_name)

@tool
def list_files(directory: str = "output") -> str:
    """List all files in the output or storage directory."""
    files = file_mgr.list_files(directory)
    return "\n".join(files) if files else "No files found"

# Collect all tools for the agent
ALL_TOOLS = [create_pdf, read_pdf, edit_pdf, delete_file, rename_file, list_files]