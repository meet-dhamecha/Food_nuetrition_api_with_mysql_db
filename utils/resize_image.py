from PIL import Image
import io
from fastapi import UploadFile


def resize_image(upload_file: UploadFile, max_size=(200, 200)) -> io.BytesIO:
    """
    Resize the uploaded image to fit within max_size, maintaining aspect ratio.
    Returns a BytesIO buffer of the resized image in JPEG format.
    """
    image = Image.open(upload_file.file)
    image.thumbnail(max_size)
    buf = io.BytesIO()
    image.save(buf, format="JPEG")
    buf.seek(0)
    return buf
