# import os
# import time
# import json
# from dotenv import load_dotenv
# from azure.cognitiveservices.vision.computervision import ComputerVisionClient
# from msrest.authentication import CognitiveServicesCredentials
# from dotenv import load_dotenv
# import os

# load_dotenv()

# subscription_key = os.environ.get("AI_SERVICE_KEY")
# endpoint = os.environ.get("AI_SERVICE_ENDPOINT")

# if not subscription_key or not endpoint:
#     raise ValueError("Environment variables AI_SERVICE_KEY and AI_SERVICE_ENDPOINT must be set")

# computervision_client = ComputerVisionClient(
#     endpoint,  # endpoint is the first positional argument
#     CognitiveServicesCredentials(subscription_key)
# )
# # ---------------------------
# # Specify image path
# # ---------------------------
# image_path = r"D:\Techisy\CV_OCR\ftp_invoices\A4AD6B60-B2BE-4201-BD87-5D671915B8CA.jpeg"

# # ---------------------------
# # Call Read API (local image)
# # ---------------------------
# print("===== Reading local image =====")

# with open(image_path, "rb") as image_stream:
#     read_response = computervision_client.read_in_stream(image_stream, raw=True)

# # Get operation ID
# read_operation_location = read_response.headers["Operation-Location"]
# operation_id = read_operation_location.split("/")[-1]

# # Poll for result
# timeout = 30  # seconds
# start_time = time.time()
# while True:
#     read_result = computervision_client.get_read_result(operation_id)
#     if read_result.status not in ['notStarted', 'running'] or (time.time() - start_time) > timeout:
#         break
#     time.sleep(1)

# # ---------------------------
# # Process results
# # ---------------------------
# if read_result.status == OperationStatusCodes.succeeded:
#     output_data = {"lines": []}
#     for page in read_result.analyze_result.read_results:
#         for line in page.lines:
#             line_info = {
#                 "text": line.text,
#                 "bounding_box": [{"x": p, "y": line.bounding_box[i+1]} if i % 2 == 0 else {} for i, p in enumerate(line.bounding_box)],
#             }
#             output_data["lines"].append(line_info)
#             print(line.text)

#     # Save results to JSON
#     json_file = "ocr_output.json"
#     with open(json_file, "w", encoding="utf-8") as jf:
#         json.dump(output_data, jf, indent=4)
#     print(f"\nOCR results saved to {json_file}")
# else:
#     print("OCR failed or timed out.")

# print("===== Done =====")

import os
import time
import json
from dotenv import load_dotenv
from azure.cognitiveservices.vision.computervision import ComputerVisionClient
from azure.cognitiveservices.vision.computervision.models import OperationStatusCodes
from msrest.authentication import CognitiveServicesCredentials
from helper import clean_invoice_data

# ==========================================================
# 1. LOAD ENVIRONMENT VARIABLES AND INITIALIZE CLIENT
# ==========================================================
load_dotenv()

subscription_key = os.getenv("AI_SERVICE_KEY")
endpoint = os.getenv("AI_SERVICE_ENDPOINT")

if not subscription_key or not endpoint:
    raise ValueError("Environment variables AI_SERVICE_KEY and AI_SERVICE_ENDPOINT must be set")

computervision_client = ComputerVisionClient(
    endpoint,
    CognitiveServicesCredentials(subscription_key)
)

# ==========================================================
# 2. DEFINE INPUT IMAGE
# ==========================================================
local_file_path = r"D:\Techisy\InvoiceMatcherV1\ftp_invoices\A4AD6B60-B2BE-4201-BD87-5D671915B8CA.jpeg"

# ==========================================================
# 3. PERFORM OCR USING AZURE COMPUTER VISION
# ==========================================================
print("===== Performing OCR on local image =====")

with open(local_file_path, "rb") as image_stream:
    read_response = computervision_client.read_in_stream(image_stream, raw=True)

# Extract operation ID
read_operation_location = read_response.headers["Operation-Location"]
operation_id = read_operation_location.split("/")[-1]

# Poll for completion
timeout = 60  # seconds
start_time = time.time()
while True:
    result = computervision_client.get_read_result(operation_id)
    if result.status not in ['notStarted', 'running'] or (time.time() - start_time) > timeout:
        break
    time.sleep(1)

if result.status != OperationStatusCodes.succeeded:
    raise RuntimeError("OCR failed or timed out.")

# ==========================================================
# 4. EXTRACT TEXT FROM OCR RESULTS
# ==========================================================
all_lines = []
for page in result.analyze_result.read_results:
    for line in page.lines:
        all_lines.append(line.text)

print("\n===== RAW OCR TEXT =====")
print("\n".join(all_lines))

# ==========================================================
# 5. CONVERT RAW TEXT TO STRUCTURED JSON
# ==========================================================
# Now, we’ll call your helper cleaning logic that parses and normalizes
# the extracted text lines into the structured format you showed.

extracted_data = {
    "raw_text": all_lines
}

cleaned_document_object = clean_invoice_data(extracted_data)

# ==========================================================
# 6. OUTPUT CLEAN STRUCTURED JSON
# ==========================================================
if cleaned_document_object:
    print("\n-------- Clean JSON Output --------")
    print(json.dumps(cleaned_document_object, indent=2, ensure_ascii=False))
else:
    print("No structured data was extracted.")
