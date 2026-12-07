"""
Custom field validators for user profiles and resume uploads.
"""
import os
import re

from django.conf import settings
from django.core.exceptions import ValidationError

ALLOWED_RESUME_EXTENSIONS = {'.pdf', '.doc', '.docx'}


def validate_resume_file(file_obj):
    """
    Validate uploaded resume files:
    - Extension must be .pdf, .doc, or .docx
    - File size must not exceed MAX_RESUME_SIZE_BYTES (5 MB)
    """
    if not file_obj:
        return

    ext = os.path.splitext(file_obj.name)[1].lower()
    if ext not in ALLOWED_RESUME_EXTENSIONS:
        raise ValidationError(
            'Unsupported file format. Please upload a PDF, DOC, or DOCX file.'
        )

    max_bytes = getattr(settings, 'MAX_RESUME_SIZE_BYTES', 5 * 1024 * 1024)
    if file_obj.size > max_bytes:
        max_mb = max_bytes // (1024 * 1024)
        raise ValidationError(
            f'Resume file size must be {max_mb} MB or smaller.'
        )


def validate_phone_number(value):
    """
    Validate optional phone numbers: allows digits, spaces, +, -, and parentheses,
    with 7 to 15 numeric digits total.
    """
    if not value:
        return

    if not re.fullmatch(r'[+\d\s\-()]+', value):
        raise ValidationError(
            'Phone number can only contain digits, spaces, +, -, and parentheses.'
        )

    digits_only = re.sub(r'\D', '', value)
    if not (7 <= len(digits_only) <= 15):
        raise ValidationError(
            'Phone number must contain between 7 and 15 digits.'
        )
