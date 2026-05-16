from pydantic import BaseModel
from typing import Optional, List

class PromptRequest(BaseModel):
    prompt: str
    session_id: str = "default"
    filename: Optional[str] = "output.pdf"

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "prompt": "Create a blue themed resume for Priya Sharma, software engineer",
                    "session_id": "user-123",
                    "filename": "priya_resume.pdf",
                }
            ]
        }
    }


class AgentResponse(BaseModel):
    response: str
    pdf_filename: Optional[str] = None
    download_url: Optional[str] = None
    session_id: str


class UploadResponse(BaseModel):
    message: str
    filename: str
    path: str
    size_bytes: int


class FileInfo(BaseModel):
    filename: str
    size_bytes: int
    download_url: str
    preview_url: str


class FileListResponse(BaseModel):
    files: List[FileInfo]
    total: int