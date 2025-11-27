def _generate_with_gemini(signature: Dict[str, Any], metadata: Dict[str, Any]) -> Optional[Dict[str, str]]:
    """Generate elite diagrams using Gemini 2.0 Flash Experimental"""
    
    if not generate_with_gemini:
        raise Exception("Gemini service not available")
    
    try:
        return generate_with_gemini(signature, metadata)
    except Exception as e:
        print(f"Gemini generation failed: {e}")
        raise
