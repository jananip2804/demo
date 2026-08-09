import os
import tempfile
import logging
from typing import Optional, Set
from fastapi import UploadFile, HTTPException

logger = logging.getLogger(__name__)

# Import magic cleanly across Windows (python-magic-bin) and Unix (python-magic)
try:
    import magic
except ImportError:
    magic = None


def safe_remove_file(file_path: Optional[str]) -> None:
    """
    Safely removes a file from disk if it exists, without raising exceptions.
    Guarantees temporary file cleanup on success, failure, or cancellation.
    """
    if file_path and os.path.exists(file_path):
        try:
            os.remove(file_path)
            logger.debug(f"Successfully cleaned up temporary file: {file_path}")
        except Exception as e:
            logger.warning(f"Failed to remove temporary file {file_path}: {e}")


def save_upload_to_tempfile(upload_file: UploadFile, max_bytes: int, suffix: str) -> str:
    """
    Streams an UploadFile into a temporary file on disk in chunks.
    Enforces maximum file size during streaming.

    Critical requirement (Section 5B):
    If the file exceeds max_bytes, the partial temp file MUST be deleted
    inside this function before raising HTTPException(413, detail="File too large").
    """
    tmp_file = tempfile.NamedTemporaryFile(delete=False, suffix=suffix)
    tmp_path = tmp_file.name
    bytes_written = 0

    try:
        chunk_size = 64 * 1024  # 64 KB chunks
        while True:
            chunk = upload_file.file.read(chunk_size)
            if not chunk:
                break
            bytes_written += len(chunk)
            if bytes_written > max_bytes:
                tmp_file.close()
                safe_remove_file(tmp_path)
                raise HTTPException(status_code=413, detail="File too large")
            tmp_file.write(chunk)
        tmp_file.close()
        return tmp_path

    except HTTPException:
        # Re-raise HTTPExceptions (such as 413) after ensuring file cleanup
        safe_remove_file(tmp_path)
        raise
    except Exception as e:
        tmp_file.close()
        safe_remove_file(tmp_path)
        logger.error(f"Error streaming upload file to temporary path: {e}")
        raise HTTPException(status_code=500, detail="Internal processing error")


def validate_extension(filename: Optional[str], allowed_extensions: Set[str]) -> None:
    """
    Validates file extension case-insensitively.
    Raises HTTP 400 'Unsupported file type' if invalid.
    """
    if not filename:
        raise HTTPException(status_code=400, detail="Unsupported file type")

    _, ext = os.path.splitext(filename)
    if ext.lower() not in allowed_extensions:
        raise HTTPException(status_code=400, detail="Unsupported file type")


def validate_mime_type(file_path: str, allowed_mimes: Set[str], file_extension: str) -> None:
    """
    Inspects magic bytes of the file to verify its actual MIME type.
    Protects against file renaming attacks (e.g., malicious.txt -> fake.mp4).

    Note on .m4a:
    .m4a uses the MPEG-4 ISO container standard. Libmagic commonly identifies .m4a
    files as 'audio/mp4' (or occasionally 'video/mp4') instead of 'audio/x-m4a'.
    To prevent false rejection of legitimate M4A uploads, 'audio/mp4' and 'video/mp4'
    are accepted specifically when the extension is .m4a.
    """
    if magic is None:
        logger.warning("python-magic library is not available. Skipping MIME byte check.")
        return

    try:
        mime_detector = magic.Magic(mime=True)
        detected_mime = mime_detector.from_file(file_path)
    except Exception as e:
        logger.error(f"Failed to extract MIME type via magic bytes: {e}")
        raise HTTPException(status_code=400, detail="Invalid or corrupted file")

    ext_lower = file_extension.lower()
    
    # Handle .m4a MPEG-4 container MIME variations
    if ext_lower == ".m4a" and detected_mime in {"audio/mp4", "video/mp4", "audio/x-m4a"}:
        return

    if detected_mime not in allowed_mimes:
        logger.warning(f"MIME mismatch for file extension {file_extension}: detected '{detected_mime}'")
        raise HTTPException(status_code=400, detail="Unsupported file type")
