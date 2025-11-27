"""
Run Unified System
Entry point to generate PDF from Link, Token, and JSON.
"""
import asyncio
import json
import os
import sys

# Add project root to path
sys.path.insert(0, os.path.dirname(__file__))

from app.services.unified_pdf_generator import UnifiedPDFGenerator

# --- INPUTS ---
FIGMA_LINK = "https://www.figma.com/community/file/1575754080520858931/login-pagejason"
FIGMA_TOKEN = os.getenv("FIGMA_TOKEN", "YOUR_FIGMA_TOKEN")

# Paste your JSON report here or load from file
JSON_REPORT_RAW = """
{
"figmaFile": {
"name": "Login Page",
"id": "1575754080520858931"
},
"tokensExport": {
"colors": {
"primary": "#3B82F6",
"secondary": "#10B981",
"neutral-900": "#111827",
"error": "#EF4444"
},
"typography": {
"heading-lg": { "fontFamily": "Inter", "fontSize": 24, "fontWeight": 700 },
"body-md": { "fontFamily": "Inter", "fontSize": 14, "fontWeight": 400 }
}
},
"structure": {
"pages": [
{
"name": "Login Page",
"frames": [
{
"name": "Desktop Login",
"componentsUsed": ["Button/Primary", "Input/Text", "Logo"]
}
]
}
]
}
}
"""

async def main():
    try:
        json_report = json.loads(JSON_REPORT_RAW)
    except json.JSONDecodeError:
        print("❌ Invalid JSON Report format")
        return

    generator = UnifiedPDFGenerator()
    
    await generator.generate(
        figma_link=FIGMA_LINK,
        figma_token=FIGMA_TOKEN,
        json_report=json_report,
        output_filename="Unified_System_Report.pdf"
    )

if __name__ == "__main__":
    asyncio.run(main())
