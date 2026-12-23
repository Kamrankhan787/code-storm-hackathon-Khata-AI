from app.services.voice_parser import parse_voice_entry


def test_roman_urdu_credit():
    assert parse_voice_entry("Ali ko 500 ka udhaar diya") == {
        "name": "Ali",
        "amount": 500.0,
        "type": "credit",
    }


def test_roman_urdu_credit_multiword_name():
    assert parse_voice_entry("Bilal Ahmed ko 1500 udhar de diya") == {
        "name": "Bilal Ahmed",
        "amount": 1500.0,
        "type": "credit",
    }


def test_roman_urdu_payment_wapas():
    assert parse_voice_entry("Usman se 800 wapas mila") == {
        "name": "Usman",
        "amount": 800.0,
        "type": "payment",
    }


def test_roman_urdu_payment_jama():
    assert parse_voice_entry("Zainab ne 1,200 jama karwaye") == {
        "name": "Zainab",
        "amount": 1200.0,
        "type": "payment",
    }


def test_urdu_script_credit_with_urdu_digits():
    assert parse_voice_entry("علی کو ۵۰۰ روپے ادھار دیا") == {
        "name": "علی",
        "amount": 500.0,
        "type": "credit",
    }


def test_urdu_script_payment_with_urdu_digits():
    assert parse_voice_entry("بلال سے ۱۲۰۰ واپس لیے") == {
        "name": "بلال",
        "amount": 1200.0,
        "type": "payment",
    }


def test_english_credit():
    assert parse_voice_entry("Farhan credit 750") == {
        "name": "Farhan",
        "amount": 750.0,
        "type": "credit",
    }


def test_english_payment():
    assert parse_voice_entry("Sadia payment 400") == {
        "name": "Sadia",
        "amount": 400.0,
        "type": "payment",
    }


def test_invalid_missing_amount():
    assert parse_voice_entry("Ali ko udhaar diya") is None


def test_invalid_missing_keyword():
    assert parse_voice_entry("Ali ko 500 rupees") is None


def test_invalid_missing_name():
    assert parse_voice_entry("500 udhaar diya") is None


def test_invalid_empty_or_ambiguous():
    assert parse_voice_entry("   ") is None
    assert parse_voice_entry("Ali 500 udhaar wapas") is None
