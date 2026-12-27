"""Unit and API tests for MoreLikeJesus Greek/Hebrew-to-English interlinear translation and PostgreSQL models."""
from unittest.mock import AsyncMock, MagicMock

from fastapi.testclient import TestClient

from app.api.v1.interlinear import _assemble_literal_en, _strip_marks
from app.models.database import BibleText, InterlinearWord, get_db
from app.scripts.interlinear_morphology import decode_morphology


def test_bible_text_model_exists():
    """BibleText SQLAlchemy model is defined for the PostgreSQL bible_text table."""
    assert BibleText.__tablename__ == "bible_text"
    cols = {c.name for c in BibleText.__table__.columns}
    assert {"translation_code", "book_number", "chapter", "verse", "text"}.issubset(cols)


def test_assemble_literal_en():
    """Assembles readable literal English from gloss_en tokens, skipping empty/~ markers."""
    words = [
        {"gloss_en": "In [the] beginning"},
        {"gloss_en": "~"},
        {"gloss_en": "created"},
        {"gloss_en": None},
        {"gloss_en": "God"},
    ]
    assert _assemble_literal_en(words) == "In [the] beginning created God"


def test_strip_marks_hebrew_and_greek():
    """Strips combining vowel points and accents for fuzzy Greek/Hebrew lookup."""
    assert _strip_marks("בְּרֵאשִׁית") == "בראשית"
    assert _strip_marks("ἀρχῇ") == "αρχη"


def test_decode_morphology():
    """Decodes STEPBible Hebrew and Greek morphology codes to English."""
    hebrew = decode_morphology("HNcmsa", "OT")
    greek = decode_morphology("G-NSM", "NT")
    assert hebrew
    assert greek


def test_translate_endpoint_with_mock_db():
    """POST /api/v1/interlinear/translate returns word-by-word English translation."""
    from app.main import app

    fake_word = InterlinearWord(
        id=1,
        testament="NT",
        book_number=43,
        chapter=1,
        verse=1,
        word_num=1,
        original="λόγος",
        translit="logos",
        strongs="G3056",
        grammar_code="G-NSM",
        grammar_en="Noun: Nominative Singular Masculine",
        gloss_en="word",
        gloss_af="woord",
        gloss_de="Wort",
        gloss_fr="parole",
        gloss_nl="woord",
        lemma="λόγος",
    )

    mock_result = MagicMock()
    mock_result.scalars.return_value.first.return_value = fake_word

    mock_db = AsyncMock()
    mock_db.execute.return_value = mock_result

    async def override_get_db():
        yield mock_db

    app.dependency_overrides[get_db] = override_get_db
    try:
        client = TestClient(app)
        resp = client.post("/api/v1/interlinear/translate", json={"text": "λόγος"})
        assert resp.status_code == 200
        body = resp.json()
        assert body["literal_en"] == "word"
        assert body["count"] == 1
        assert body["tokens"][0]["strongs"] == "G3056"
        assert body["tokens"][0]["gloss_en"] == "word"
    finally:
        app.dependency_overrides.clear()
