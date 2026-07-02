from fastapi import APIRouter, UploadFile, File, HTTPException, BackgroundTasks, status
import uuid
import shutil
from pathlib import Path

from backend.app.core.logger import logger
from backend.app.core.config import settings
from backend.app.services.preprocessing.validator import VideoValidator
from backend.app.services.preprocessing.pipeline import VideoProcessingPipeline
from backend.app.core.exceptions import BaseAPIException

router = APIRouter()

@router.post("/upload", status_code=status.HTTP_202_ACCEPTED)
async def upload_video(background_tasks: BackgroundTasks, file: UploadFile = File(...)):
    """
    Video upload API endpoint.
    Why it exists: Serves as the primary entry point for user videos into the system.
    Responsibilities: Validate file extension/size, save file securely with unique ID, and initiate processing.
    How it connects: Triggers the video processing pipeline.
    Future AI Modules: Will trigger async distributed tasks (via Celery/Kafka) to run heavy AI models.
    """
    logger.info(f"Received upload request for file: {file.filename}")
    
    # Pre-save validation (Extension)
    try:
        VideoValidator.validate_extension(file.filename)
    except BaseAPIException as e:
        raise HTTPException(status_code=e.status_code, detail=e.detail)

    upload_id = str(uuid.uuid4())
    ext = Path(file.filename).suffix.lower()
    secure_filename = f"{upload_id}{ext}"
    file_path = settings.UPLOAD_DIR / secure_filename

    try:
        # Stream file to disk to handle large files efficiently
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
            
        # Post-save validation (Size)
        file_size = file_path.stat().st_size
        VideoValidator.validate_size(file_size)
        
    except Exception as e:
        logger.error(f"Error during file upload: {str(e)}")
        if file_path.exists():
            file_path.unlink() # Cleanup on failure
        raise HTTPException(status_code=500, detail="Failed to save uploaded file.")
    finally:
        await file.close()

    logger.info(f"File successfully saved as {secure_filename} with ID: {upload_id}")
    
    # Initiate Background Pipeline
    background_tasks.add_task(VideoProcessingPipeline.run, file_path, upload_id)

    return {"upload_id": upload_id, "filename": secure_filename, "status": "processing_started"}
