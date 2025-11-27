import re
from typing import Optional

def extract_figma_file_id(figma_url: str) -> Optional[str]:
    """Extract Figma file ID from URL"""
    pattern = r'figma\.com/(?:file|community/file)/([a-zA-Z0-9]+)'
    match = re.search(pattern, figma_url)
    return match.group(1) if match else None

def is_valid_figma_url(url: str) -> bool:
    """Validate Figma URL format"""
    return bool(re.match(r'https://www\.figma\.com/(?:file|community/file)/[a-zA-Z0-9]+', url))