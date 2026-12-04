"""Unit tests for parse_symptom_extraction (pure parsing, no Sarvam calls)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.services.sarvam_service import parse_symptom_extraction  # noqa: E402

FENCE = "```"
TRANSCRIPT = "mujhe bukhar hai"
FALLBACK = {"symptoms": [], "urgency": "low", "free_text": TRANSCRIPT}


def test_plain_json_object_is_parsed():
    out = parse_symptom_extraction(
        '{"symptoms": ["fever", "headache"], "urgency": "medium", "free_text": "fever and headache"}',
        TRANSCRIPT,
    )
    assert out == {"symptoms": ["fever", "headache"], "urgency": "medium", "free_text": "fever and headache"}


def test_code_fenced_json_is_parsed():
    content = FENCE + 'json\n{"symptoms": ["cough"], "urgency": "low", "free_text": "cough"}\n' + FENCE
    assert parse_symptom_extraction(content, TRANSCRIPT)["symptoms"] == ["cough"]


def test_none_content_falls_back():
    assert parse_symptom_extraction(None, TRANSCRIPT) == FALLBACK


def test_invalid_json_falls_back():
    assert parse_symptom_extraction("fever, headache", TRANSCRIPT) == FALLBACK


def test_json_list_instead_of_object_falls_back():
    # Valid JSON but not an object: callers call .get() on the result.
    assert parse_symptom_extraction('["fever", "cough"]', TRANSCRIPT) == FALLBACK


def test_bare_string_symptoms_become_single_item_list():
    # Otherwise len("fever") == 5 would count as five symptoms in triage.
    out = parse_symptom_extraction('{"symptoms": "fever", "urgency": "low"}', TRANSCRIPT)
    assert out["symptoms"] == ["fever"]


def test_non_string_and_blank_symptoms_are_dropped():
    out = parse_symptom_extraction('{"symptoms": ["fever", 3, null, "  ", " cough "]}', TRANSCRIPT)
    assert out["symptoms"] == ["fever", "cough"]


def test_missing_fields_get_defaults():
    out = parse_symptom_extraction('{"symptoms": ["fever"]}', TRANSCRIPT)
    assert out == {"symptoms": ["fever"], "urgency": "low", "free_text": TRANSCRIPT}


def test_non_string_urgency_and_free_text_get_defaults():
    out = parse_symptom_extraction('{"symptoms": [], "urgency": 2, "free_text": null}', TRANSCRIPT)
    assert out["urgency"] == "low"
    assert out["free_text"] == TRANSCRIPT


def test_urgency_casing_is_left_for_triage_to_normalise():
    out = parse_symptom_extraction('{"symptoms": ["chest pain"], "urgency": "High"}', TRANSCRIPT)
    assert out["urgency"] == "High"
