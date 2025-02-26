import unittest
from unittest.mock import patch, MagicMock
import io
import json
from fastapi import HTTPException
from services.file import (
    process_file_data,
    get_file_name,
    delete_file,
    process_file,
    process_docx,
    process_pptx,
    process_pdf,
    process_spreadsheet,
    process_text_file,
    process_json,
    process_image,
)


class TestFileService(unittest.TestCase):

    @patch("services.file.google_service")
    def test_process_file_data_success(self, mock_google_service):
        mock_google_service.files.return_value.get_media.return_value.execute.return_value = (
            b"test data"
        )
        mock_google_service.files.return_value.get.return_value.execute.return_value = {
            "name": "test.txt"
        }

        with patch("services.file.process_file") as mock_process_file:
            mock_process_file.return_value = "Processed content"
            result = process_file_data("test_file_id")
            self.assertEqual(result, "Processed content")
            mock_google_service.files.return_value.get_media.assert_called_once_with(
                fileId="test_file_id"
            )
            mock_google_service.files.return_value.get.assert_called_once_with(
                fileId="test_file_id", fields="name"
            )
            mock_process_file.assert_called_once_with("test.txt", b"test data")

    @patch("services.file.google_service")
    def test_process_file_data_exception(self, mock_google_service):
        mock_google_service.files.return_value.get_media.side_effect = Exception(
            "Test error"
        )
        with self.assertRaises(HTTPException) as context:
            process_file_data("test_file_id")
        self.assertEqual(context.exception.status_code, 400)
        self.assertEqual(context.exception.detail, "Error fetching file: Test error")

    @patch("services.file.google_service")
    def test_get_file_name_success(self, mock_google_service):
        mock_google_service.files.return_value.get.return_value.execute.return_value = {
            "name": "test.txt"
        }
        result = get_file_name("test_file_id")
        self.assertEqual(result, "test.txt")
        mock_google_service.files.return_value.get.assert_called_once_with(
            fileId="test_file_id", fields="name"
        )

    @patch("services.file.google_service")
    def test_get_file_name_exception(self, mock_google_service):
        mock_google_service.files.return_value.get.side_effect = Exception("Test error")
        with self.assertRaises(HTTPException) as context:
            get_file_name("test_file_id")
        self.assertEqual(context.exception.status_code, 400)
        self.assertEqual(context.exception.detail, "Error fetching file: Test error")

    @patch("services.file.google_service")
    def test_delete_file_success(self, mock_google_service):
        delete_file("test_file_id")
        mock_google_service.files.return_value.delete.assert_called_once_with(
            fileId="test_file_id"
        )

    @patch("services.file.google_service")
    def test_delete_file_exception(self, mock_google_service):
        from googleapiclient.errors import HttpError

        mock_resp = MagicMock()
        mock_resp.status = 404
        mock_resp.reason = "File not found"
        mock_google_service.files.return_value.delete.side_effect = HttpError(
            mock_resp, b"File not found"
        )
        with self.assertRaises(HTTPException) as context:
            delete_file("test_file_id")
        self.assertEqual(context.exception.status_code, 400)
        self.assertTrue("Error deleting file" in context.exception.detail)

    def test_process_file_docx(self):
        with patch("services.file.process_docx") as mock_process_docx:
            mock_process_docx.return_value = {"text": "Document content"}
            result = process_file("test.docx", b"test data")
            self.assertEqual(result, {"text": "Document content"})
            mock_process_docx.assert_called_once()

    def test_process_file_pdf(self):
        with patch("services.file.process_pdf") as mock_process_pdf:
            mock_process_pdf.return_value = {"text": "PDF content"}
            result = process_file("test.pdf", b"test data")
            self.assertEqual(result, {"text": "PDF content"})
            mock_process_pdf.assert_called_once_with(b"test data")

    def test_process_file_xlsx(self):
        with patch("services.file.process_spreadsheet") as mock_process_spreadsheet:
            mock_process_spreadsheet.return_value = {"sheet_data": {"Sheet1": {}}}
            result = process_file("test.xlsx", b"test data")
            self.assertEqual(result, {"sheet_data": {"Sheet1": {}}})
            mock_process_spreadsheet.assert_called_once()

    def test_process_file_pptx(self):
        with patch("services.file.process_pptx") as mock_process_pptx:
            mock_process_pptx.return_value = {"text": "Presentation content"}
            result = process_file("test.pptx", b"test data")
            self.assertEqual(result, {"text": "Presentation content"})
            mock_process_pptx.assert_called_once()

    def test_process_file_image(self):
        with patch("services.file.process_image") as mock_process_image:
            mock_process_image.return_value = {"image_text": "Image text"}
            for ext in [".jpg", ".jpeg", ".png", ".webp", ".bmp", ".gif"]:
                result = process_file(f"test{ext}", b"test data")
                self.assertEqual(result, {"image_text": "Image text"})
                mock_process_image.assert_called()

    def test_process_file_text(self):
        with patch("services.file.process_text_file") as mock_process_text_file:
            mock_process_text_file.return_value = {"text_data": "Text content"}
            for ext in [".txt", ".md", ".log"]:
                result = process_file(f"test{ext}", b"test data")
                self.assertEqual(result, {"text_data": "Text content"})
                mock_process_text_file.assert_called()

    def test_process_file_json(self):
        with patch("services.file.process_json") as mock_process_json:
            mock_process_json.return_value = {"json_data": {"key": "value"}}
            result = process_file("test.json", b"test data")
            self.assertEqual(result, {"json_data": {"key": "value"}})
            mock_process_json.assert_called_once()

    def test_process_file_unsupported(self):
        result = process_file("test.unknown", b"test data")
        self.assertIsNone(result)

    @patch("services.file.Document")
    def test_process_docx(self, mock_document_class):
        mock_document = MagicMock()
        mock_document.paragraphs = [
            MagicMock(text="Paragraph 1"),
            MagicMock(text="Paragraph 2"),
        ]
        mock_document_class.return_value = mock_document
        mock_document.part.rels = {}
        result = process_docx(io.BytesIO(b"test data"))
        self.assertEqual(
            result, {"docx_data": {"text": "Paragraph 1\nParagraph 2", "images": []}}
        )
        mock_document_class.assert_called_once()

    @patch("services.file.Presentation")
    def test_process_pptx(self, mock_presentation_class):
        mock_presentation = MagicMock()
        mock_slide = MagicMock()
        mock_shape = MagicMock()
        mock_shape.text = "Slide text"
        mock_slide.shapes = [mock_shape]
        mock_presentation.slides = [mock_slide]
        mock_presentation_class.return_value = mock_presentation
        mock_slide.part.rels = {}
        result = process_pptx(io.BytesIO(b"test data"))
        self.assertEqual(result, {"pptx_data": {"text": "Slide text", "images": []}})
        mock_presentation_class.assert_called_once()

    @patch("services.file.PdfReader")
    @patch("services.file.fitz.open")
    def test_process_pdf(self, mock_fitz_open, mock_pdf_reader_class):
        mock_pdf_reader = MagicMock()
        mock_page = MagicMock()
        mock_page.extract_text.return_value = "Page content"
        mock_pdf_reader.pages = [mock_page]
        mock_pdf_reader_class.return_value = mock_pdf_reader
        mock_fitz_doc = MagicMock()
        mock_fitz_page = MagicMock()
        mock_fitz_page.number = 0
        mock_fitz_page.get_images.return_value = []
        mock_fitz_doc.__iter__.return_value = [mock_fitz_page]
        mock_fitz_open.return_value = mock_fitz_doc
        result = process_pdf(b"test data")
        expected = {
            "pdf_data": {"page_number: 1": {"text": "Page content", "images": []}}
        }
        self.assertEqual(result, expected)
        mock_pdf_reader_class.assert_called_once()
        mock_fitz_open.assert_called_once()

    @patch("services.file.pd.ExcelFile")
    @patch("services.file.load_workbook")
    @patch("services.file.pd.read_excel")
    def test_process_spreadsheet(
        self, mock_read_excel, mock_load_workbook, mock_excel_file_class
    ):
        mock_excel_file = MagicMock()
        mock_excel_file.sheet_names = ["Sheet1"]
        mock_excel_file_class.return_value = mock_excel_file
        mock_df = MagicMock()
        mock_df.to_json.return_value = '{"data": "value"}'
        mock_read_excel.return_value = mock_df
        mock_workbook = MagicMock()
        mock_sheet = MagicMock()
        mock_sheet._images = []
        mock_workbook.__getitem__.return_value = mock_sheet
        mock_workbook.sheetnames = ["Sheet1"]
        mock_load_workbook.return_value = mock_workbook
        result = process_spreadsheet(io.BytesIO(b"test data"))
        expected = {"sheet_data": {"sheet_name: Sheet1": {"data": "value"}}}
        self.assertEqual(result, expected)
        mock_excel_file_class.assert_called_once()
        mock_load_workbook.assert_called_once()
        mock_read_excel.assert_called_once()

    def test_process_text_file(self):
        mock_file = MagicMock()
        mock_file.read.return_value = b"test content"
        result = process_text_file(mock_file)
        self.assertEqual(result, {"text_data": "test content"})
        mock_file.read.assert_called_once()

    def test_process_json_valid(self):
        mock_file = MagicMock()
        mock_file.read.return_value = b'{"key": "value"}'
        with patch("json.load", return_value={"key": "value"}):
            result = process_json(mock_file)
        self.assertEqual(result, {"json_data": {"key": "value"}})

    def test_process_json_invalid(self):
        mock_file = MagicMock()
        with patch(
            "json.load", side_effect=json.JSONDecodeError("Invalid JSON", "", 0)
        ):
            result = process_json(mock_file)
        self.assertEqual(result, {"error": "Invalid JSON format"})

    @patch("services.file.Image.open")
    @patch("services.file.pytesseract.image_to_string")
    @patch("services.file.blip_processor")
    @patch("services.file.blip_model")
    @patch("services.file.yolo_model")
    def test_process_image_bytes(
        self,
        mock_yolo,
        mock_blip_model,
        mock_blip_processor,
        mock_pytesseract,
        mock_image_open,
    ):
        mock_image = MagicMock()
        mock_image_open.return_value = mock_image
        mock_image.convert.return_value = "RGB_IMAGE"
        mock_pytesseract.return_value = "Extracted text"
        mock_inputs = {"input": "value"}
        mock_blip_processor.return_value = mock_inputs
        mock_caption_ids = MagicMock()
        mock_blip_model.generate.return_value = mock_caption_ids
        mock_blip_processor.decode.return_value = "Image caption"
        mock_result = MagicMock()
        mock_box = MagicMock()
        mock_box.cls = [0]
        mock_box.conf = [0.95]
        mock_result.boxes = [mock_box]
        mock_yolo.return_value = [mock_result]
        mock_yolo.names = {0: "person"}
        result = process_image(b"image data")
        expected = {
            "image_text": "Extracted text",
            "image_caption": "Image caption",
            "image_objects": [
                {"image_object_label": "person", "image_object_confidence": 0.95}
            ],
        }
        self.assertEqual(result, expected)
        mock_image_open.assert_called_once()
        mock_pytesseract.assert_called_once_with(mock_image)
        mock_blip_processor.assert_called_once_with(
            mock_image.convert.return_value, return_tensors="pt"
        )
        mock_blip_model.generate.assert_called_once_with(**mock_inputs)
        mock_blip_processor.decode.assert_called_once_with(
            mock_caption_ids[0], skip_special_tokens=True
        )
        mock_yolo.assert_called_once_with(mock_image)

    @patch("services.file.Image.open")
    def test_process_image_invalid_format(self, mock_image_open):
        mock_image_open.side_effect = Exception("Invalid format")
        with self.assertRaises(HTTPException) as context:
            process_image(b"invalid image data")
        self.assertEqual(context.exception.status_code, 400)
        self.assertEqual(
            context.exception.detail, "Invalid image format: Invalid format"
        )


if __name__ == "__main__":
    unittest.main()
