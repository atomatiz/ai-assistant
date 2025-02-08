import io
from fastapi import APIRouter, HTTPException
from googleapiclient.errors import HttpError
from utils.google import googleServices
import torch
import pytesseract
import pandas as pd
import json
from io import BytesIO
from PIL import Image
from pypdf import PdfReader
import fitz
from pptx import Presentation
from docx import Document
from openpyxl import load_workbook
from transformers import BlipProcessor, BlipForConditionalGeneration
from ultralytics import YOLO


# router = APIRouter()

google_service = googleServices.get_drive_service()

# Load image captioning model
blip_processor = BlipProcessor.from_pretrained("Salesforce/blip-image-captioning-large")
blip_model = BlipForConditionalGeneration.from_pretrained(
    "Salesforce/blip-image-captioning-large"
)

# Load image object detection model
yolo_model = YOLO("yolov8n.pt")


# @router.get("/file/{file_id}")
def process_file_data(file_id):
    try:
        file_data = google_service.files().get_media(fileId=file_id).execute()
        file_name = google_service.files().get(fileId=file_id, fields="name").execute()
        result = process_file(file_name["name"], file_data)
        return str(result)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error fetching file: {str(e)}")

# @router.get("/file/{file_id}/name")
def get_file_name(file_id):
    try:
        file_name = google_service.files().get(fileId=file_id, fields="name").execute()
        return str(file_name["name"])
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error fetching file: {str(e)}")


# @router.delete("/file/{file_id}")
def delete_file(file_id: str):
    try:
        google_service.files().delete(fileId=file_id).execute()
        # return {"message": f"File with ID {file_id} deleted successfully"}
    except HttpError as e:
        raise HTTPException(status_code=400, detail=f"Error deleting file: {e}")


def process_file(file_name: str, file_data):
    if file_name.endswith(".docx"):
        text_data = process_docx(BytesIO(file_data))
        return {**text_data}

    elif file_name.endswith(".pdf"):
        text_data = process_pdf(file_data)
        return {**text_data}

    elif file_name.endswith(".xlsx"):
        spreadsheet_data = process_spreadsheet(BytesIO(file_data))
        return {**spreadsheet_data}

    elif file_name.endswith(".pptx"):
        text_data = process_pptx(BytesIO(file_data))
        return {**text_data}

    elif file_name.endswith(
        (".jpg", ".jpeg", ".png", ".webp", ".bmp", ".gif")
    ):
        return process_image(BytesIO(file_data))

    elif file_name.endswith((".txt", ".md", ".log")):
        return process_text_file(BytesIO(file_data))

    elif file_name.endswith(".json"):
        return process_json(BytesIO(file_data))

    else:
        return None
    



def process_docx(file):
    doc = Document(file)
    text = "\n".join([p.text for p in doc.paragraphs])
    images = []
    for rel in doc.part.rels:
        if "image" in doc.part.rels[rel].target_ref:
            img = Image.open(BytesIO(doc.part.rels[rel].target_part.blob))
            images.append(process_image(img))
    return {"docx_data": { "text": text, "images": images }}

def process_pptx(file):
    prs = Presentation(file)
    images = []
    text = "\n".join(
        [
            shape.text
            for slide in prs.slides
                for shape in slide.shapes
                    if hasattr(shape, "text")
        ]
    )
    for slide in prs.slides:
        for rel in slide.part.rels:
            if "image" in slide.part.rels[rel].target_ref:
                img_bytes = BytesIO(slide.part.rels[rel].target_part.blob)
                img = Image.open(img_bytes)
                images.append(img)
    return {"pptx_data": {"text": text, "images": images}}

def process_pdf(file_data):
    file_stream = io.BytesIO(file_data)
    text_reader = PdfReader(file_stream)
    image_reader = fitz.open(stream=file_data, filetype="pdf")
    pdf_data = {}

    for page_num, page in enumerate(text_reader.pages, start=1):
        pdf_data[f"page_number: {page_num}"] = page.extract_text().strip()
    for page in image_reader:
        page_main_number = f"page_number: {page.number + 1}"
        page_images = []
        for img in page.get_images(full=True):
            xref = img[0]
            base_image = image_reader.extract_image(xref)
            img_bytes = base_image["image"]
            img = Image.open(BytesIO(img_bytes))
            page_images.append(process_image(img))
        if page_main_number in pdf_data:
            pdf_data[page_main_number] = {
                "text": pdf_data[page_main_number],
                "images": page_images,
            }
        else:
            pdf_data[page_main_number] = {"text": "", "images": page_images}

    return {"pdf_data": pdf_data}


def process_spreadsheet(file):
    xlsx = pd.ExcelFile(file)
    wb = load_workbook(file, data_only=True)
    images = []
    sheets_data = {
            f"sheet_name: {sheet_name}": json.loads(pd.read_excel(xlsx, sheet_name).to_json())
            for sheet_name in xlsx.sheet_names
    }
    for sheet_name in wb.sheetnames:
        sheet = wb[sheet_name]
        sheet_main_name = f"sheet_name: {sheet_name}"
        for image in sheet._images:
            img_bytes = BytesIO(image._data())
            img = Image.open(img_bytes)
            images.append(process_image(img))
            if sheet_main_name in sheets_data:
                sheets_data[sheet_main_name]["images"] = images
    return {"sheet_data": sheets_data}

def process_text_file(file):
    text = file.read().decode("utf-8")
    return {"text_data": text}


def process_json(file):
    try:
        data = json.load(file)
        return {"json_data": data}
    except json.JSONDecodeError:
        return {"error": "Invalid JSON format"}


def process_image(image):
    # Extract texts from image
    if isinstance(image, bytes) or isinstance(image, BytesIO):
        try:
            image = Image.open(BytesIO(image)) if isinstance(image, bytes) else Image.open(image)
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"Invalid image format: {e}")

    extracted_text = pytesseract.image_to_string(image)

    # Generate caption for image
    inputs = blip_processor(image.convert("RGB"), return_tensors="pt")
    with torch.no_grad():
        caption_ids = blip_model.generate(**inputs)
    caption = blip_processor.decode(caption_ids[0], skip_special_tokens=True)

    # Detect objects from image
    detection_results = yolo_model(image)
    objects_detected = []
    for result in detection_results:
        for box in result.boxes:
            class_id = int(box.cls[0])
            confidence = float(box.conf[0])
            label = yolo_model.names[class_id]
            objects_detected.append({"image_object_label": label, "image_object_confidence": confidence})
    objects = objects_detected

    return {"image_text": extracted_text, "image_caption": caption, "image_objects": objects}
