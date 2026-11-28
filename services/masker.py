"""
PII Masker Module

Detects and masks Personally Identifiable Information (PII) in text using Microsoft Presidio.
Supports: Person names, Email addresses, Canadian SIN, Pakistan CNIC, Credit Card numbers

Usage:
    from services.masker import mask_pii
    masked_text = mask_pii("Hi, I'm John and my email is john@example.com")
"""

import logging
from typing import Optional

from presidio_analyzer import AnalyzerEngine, PatternRecognizer, Pattern
from presidio_anonymizer import AnonymizerEngine
from presidio_anonymizer.entities import OperatorConfig

logger = logging.getLogger("services.masker")

# =============================================================================
# Module-level initialization (loaded once on import)
# =============================================================================

# Regex patterns for custom PII types
SIN_PATTERN = r"\b\d{3}-\d{3}-\d{3}\b"      # Canadian SIN: XXX-XXX-XXX
CNIC_PATTERN = r"\b\d{5}-\d{7}-\d\b"         # Pakistan CNIC: XXXXX-XXXXXXX-X

# Supported entity types
SUPPORTED_ENTITIES = ["PERSON", "EMAIL_ADDRESS", "CA_SIN", "PK_CNIC", "CREDIT_CARD"]

# Operator configurations for masking (maps entity type to placeholder token)
OPERATORS = {
    "PERSON": OperatorConfig("replace", {"new_value": "<PERSON>"}),
    "EMAIL_ADDRESS": OperatorConfig("replace", {"new_value": "<EMAIL>"}),
    "CA_SIN": OperatorConfig("replace", {"new_value": "<SIN>"}),
    "PK_CNIC": OperatorConfig("replace", {"new_value": "<CNIC>"}),
    "CREDIT_CARD": OperatorConfig("replace", {"new_value": "<CREDIT_CARD>"}),
}

# Lazy-loaded engines (initialized on first use)
_analyzer: Optional[AnalyzerEngine] = None
_anonymizer: Optional[AnonymizerEngine] = None


def _get_analyzer() -> AnalyzerEngine:
    """
    Get or create the Presidio AnalyzerEngine with custom recognizers.
    Uses lazy loading to avoid initialization overhead until first use.
    """
    global _analyzer
    if _analyzer is not None:
        return _analyzer

    logger.info("Initializing Presidio AnalyzerEngine...")

    # Create base analyzer (loads spaCy en_core_web_sm model)
    _analyzer = AnalyzerEngine()

    # Add Canadian SIN recognizer
    sin_recognizer = PatternRecognizer(
        supported_entity="CA_SIN",
        name="Canadian SIN Recognizer",
        patterns=[Pattern(name="sin_pattern", regex=SIN_PATTERN, score=0.9)],
        context=["sin", "social insurance", "social insurance number"]
    )

    # Add Pakistan CNIC recognizer
    cnic_recognizer = PatternRecognizer(
        supported_entity="PK_CNIC",
        name="Pakistan CNIC Recognizer",
        patterns=[Pattern(name="cnic_pattern", regex=CNIC_PATTERN, score=0.9)],
        context=["cnic", "national identity", "identity card"]
    )

    _analyzer.registry.add_recognizer(sin_recognizer)
    _analyzer.registry.add_recognizer(cnic_recognizer)

    logger.info("AnalyzerEngine initialized with custom recognizers")
    return _analyzer


def _get_anonymizer() -> AnonymizerEngine:
    """Get or create the Presidio AnonymizerEngine."""
    global _anonymizer
    if _anonymizer is None:
        _anonymizer = AnonymizerEngine()
    return _anonymizer


# =============================================================================
# Public API
# =============================================================================

def mask_pii(text: str) -> str:
    """
    Mask PII in text by replacing it with placeholder tokens.

    Args:
        text: Input text that may contain PII

    Returns:
        Text with PII replaced:
        - Person names -> <PERSON>
        - Email addresses -> <EMAIL>
        - Canadian SIN -> <SIN>
        - Pakistan CNIC -> <CNIC>
        - Credit Card numbers -> <CREDIT_CARD>

    Example:
        >>> mask_pii("Contact John at john@email.com")
        'Contact <PERSON> at <EMAIL>'
    """
    if not text or not text.strip():
        return text

    logger.info("PII Masker: Starting preprocessing")
    logger.info(f"PII Masker: Input query: {text}")

    analyzer = _get_analyzer()
    anonymizer = _get_anonymizer()

    # Capitalize each word for better NER detection (spaCy expects proper capitalization)
    # We'll analyze the title-cased version but mask the original text
    capitalized_text = text.title()

    # Detect PII entities on capitalized text
    results = analyzer.analyze(text=capitalized_text, language="en", entities=SUPPORTED_ENTITIES)

    if not results:
        logger.info("PII Masker: No PII detected, returning original query")
        return text

    # Map entity types to human-readable descriptions
    entity_descriptions = {
        "PERSON": "person name",
        "EMAIL_ADDRESS": "email address",
        "CA_SIN": "Canadian SIN",
        "PK_CNIC": "Pakistan CNIC",
        "CREDIT_CARD": "credit card number",
    }

    # Log each detected entity and the masking action
    logger.info(f"PII Masker: Detected {len(results)} PII entities")
    for r in results:
        detected_value = text[r.start:r.end]
        entity_desc = entity_descriptions.get(r.entity_type, r.entity_type)
        logger.info(f"PII Masker: Masking {entity_desc} -> '{detected_value}'")

    # Mask detected PII
    anonymized = anonymizer.anonymize(text=text, analyzer_results=results, operators=OPERATORS)

    logger.info(f"PII Masker: Output query: {anonymized.text}")
    logger.info("PII Masker: Preprocessing complete")

    return anonymized.text


# =============================================================================
# Test Cases
# =============================================================================

if __name__ == "__main__":
    print("Testing PII Masker\n" + "=" * 50)

    test_cases = [
        ("Person + Email", "Hi, I'm Sameer and my email is sameer@example.com"),
        ("Canadian SIN", "My SIN is 123-456-789 and I need help"),
        ("Pakistan CNIC", "My CNIC number is 12345-1234567-9, can you assist?"),
        ("Credit Card", "My credit card number is 4111-1111-1111-1111"),
        ("Multiple PII", "Hello, my name is Ahmed Khan. Email: ahmed@company.org. "
                         "SIN: 987-654-321, CNIC: 35201-1234567-3, Card: 5500 0000 0000 0004."),
    ]

    for name, text in test_cases:
        print(f"\n{name}:")
        print(f"  Input:  {text}")
        print(f"  Output: {mask_pii(text)}")

    print("\n" + "=" * 50 + "\nAll tests completed!")
