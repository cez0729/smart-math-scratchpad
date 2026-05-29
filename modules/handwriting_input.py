def get_handwriting_guidelines() -> list[str]:
    """
    Return user guidance for the handwriting input prototype.
    """
    return [
        "Write one algebra step per line.",
        "Make sure each equation or expression is clear.",
        "After uploading or taking a photo, confirm the text manually.",
        "The current prototype does not perform automatic OCR.",
        "The confirmed text will be analyzed by the Smart Notebook analyzer."
    ]


def validate_confirmed_text(text: str) -> tuple[bool, str]:
    """
    Validate confirmed handwriting text before analysis.
    """
    if not text or not text.strip():
        return False, "Please enter or confirm the recognized text first."

    lines = [line.strip() for line in text.splitlines() if line.strip()]

    if len(lines) < 2:
        return False, "Please provide at least two algebra steps for analysis."

    return True, "Confirmed text is ready for analysis."


def get_image_caption(source_name: str) -> str:
    """
    Return image preview caption based on input source.
    """
    if source_name == "Upload Image":
        return "Uploaded handwriting image"

    if source_name == "Take Photo":
        return "Camera handwriting image"

    return "Handwriting image preview"