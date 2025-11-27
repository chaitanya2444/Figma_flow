"""
Interactive Elite Generator
Prompts for Figma Link, Token, and JSON Report to generate Epic Output.
"""
import asyncio
import json
import os
import sys

# Add project root to path
sys.path.insert(0, os.path.dirname(__file__))

from app.services.unified_pdf_generator import UnifiedPDFGenerator

def get_multiline_input(prompt):
    print(prompt)
    print("(Press Ctrl+Z then Enter on Windows, or Ctrl+D on Unix to finish)")
    contents = []
    while True:
        try:
            line = input()
        except EOFError:
            break
        contents.append(line)
    return "\n".join(contents)

async def main():
    print("=" * 60)
    print("ELITE SYSTEM ARCHITECTURE GENERATOR")
    print("=" * 60)
    print("This tool generates an EPIC PDF report from your Figma inputs.\n")

    # 1. Figma Link Input
    figma_link = input("1. Enter Figma Link: ").strip()
    while not figma_link:
        print("Error: Figma Link is required.")
        figma_link = input("1. Enter Figma Link: ").strip()

    # 2. Figma Token Input
    print("\n2. Enter Figma Token (Optional - Press Enter to skip)")
    figma_token = input("   Token: ").strip()
    if not figma_token:
        figma_token = None

    # 3. JSON Report Input
    print("\n3. Paste JSON Report (Optional - Press Enter to skip)")
    print("   (Paste the full JSON content below, then press Ctrl+Z + Enter to finish)")
    json_input = get_multiline_input("   --- PASTE JSON BELOW ---")
    
    json_report = None
    if json_input.strip():
        try:
            json_report = json.loads(json_input)
            print("\n✅ Valid JSON Report received!")
        except json.JSONDecodeError:
            print("\n❌ Invalid JSON format provided. Proceeding without JSON report.")
            json_report = None

    print("\n" + "=" * 60)
    print("GENERATING EPIC OUTPUT...")
    print("=" * 60)

    generator = UnifiedPDFGenerator()
    
    output_path = await generator.generate(
        figma_link=figma_link,
        figma_token=figma_token,
        json_report=json_report,
        output_filename="Epic_Architecture_Report.pdf"
    )
    
    print("\n" + "=" * 60)
    print(f"🚀 EPIC OUTPUT GENERATED: {output_path}")
    print("=" * 60)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nOperation cancelled by user.")
