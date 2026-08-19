from pathlib import Path
from uuid import uuid4

from fastapi import FastAPI, File, Form, UploadFile
from fastapi.responses import JSONResponse


app = FastAPI(
    title="Learning Documents API",
    description="API upload tài liệu học tập",
    version="1.0.0",
)


UPLOAD_FOLDER = Path("storage/documents")

UPLOAD_FOLDER.mkdir(
    parents=True,
    exist_ok=True,
)


ALLOWED_DOCUMENT_TYPES = [
    "lecture",
    "assignment",
    "reference",
]

ALLOWED_EXTENSIONS = [
    ".pdf",
    ".doc",
    ".docx",
    ".ppt",
    ".pptx",
]

MAX_FILE_SIZE = 10 * 1024 * 1024


@app.post("/documents")
async def upload_document(
    title: str = Form(...),
    course_code: str = Form(...),
    document_type: str = Form(...),
    description: str = Form(""),
    document: UploadFile = File(...),
):

    title = title.strip()

    if not title:
        return JSONResponse(
            status_code=400,
            content={
                "success": False,
                "message": "Document title is required",
            },
        )


    course_code = course_code.strip().upper()

    if not course_code:
        return JSONResponse(
            status_code=400,
            content={
                "success": False,
                "message": "Course code is required",
            },
        )


    document_type = document_type.strip().lower()

    if document_type not in ALLOWED_DOCUMENT_TYPES:
        return JSONResponse(
            status_code=400,
            content={
                "success": False,
                "message": "Document type is not allowed",
            },
        )


    original_filename = document.filename or ""

    if not original_filename:
        return JSONResponse(
            status_code=400,
            content={
                "success": False,
                "message": "File name is required",
            },
        )


    extension = Path(original_filename).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        return JSONResponse(
            status_code=400,
            content={
                "success": False,
                "message": "File type is not allowed",
            },
        )


    content = await document.read()


    if len(content) == 0:
        return JSONResponse(
            status_code=400,
            content={
                "success": False,
                "message": "File cannot be empty",
            },
        )


    if len(content) > MAX_FILE_SIZE:
        return JSONResponse(
            status_code=413,
            content={
                "success": False,
                "message": "File size must not exceed 10 MB",
            },
        )


    stored_filename = f"{uuid4().hex}{extension}"

    file_path = UPLOAD_FOLDER / stored_filename


    with open(file_path, "wb") as output_file:
        output_file.write(content)


    return {
        "success": True,
        "message": "Document uploaded successfully",
        "data": {
            "title": title,
            "course_code": course_code,
            "document_type": document_type,
            "description": description,
            "original_filename": original_filename,
            "stored_filename": stored_filename,
            "file_path": str(file_path),
        },
    }