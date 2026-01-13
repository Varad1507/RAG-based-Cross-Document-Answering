import pytesseract
from PIL import Image
import re
from sentence_transformers import SentenceTransformer, util

pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

model = SentenceTransformer("all-MiniLM-L6-v2")


def clean_ocr_text(text: str) -> str:
    lines = text.splitlines()
    lines = [l.strip() for l in lines if len(l.strip()) > 3]
    text = " ".join(lines)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def confidence_level(score: float) -> str:
    if score >= 0.70:
        return "High (clear relevance to question)"
    elif score >= 0.40:
        return "Medium (partial relevance)"
    else:
        return "Low (weak or noisy OCR signal)"


def answer_from_image(image_path: str, question: str):
    image = Image.open(image_path)

    raw_text = pytesseract.image_to_string(image)

    if not raw_text.strip():
        return {
            "answer": "No readable text detected in the image.",
            "confidence": 0.15,
            "confidence_level": "Low (no text detected)"
        }

    cleaned_text = clean_ocr_text(raw_text)

    sentences = re.split(r"[.\n]", cleaned_text)
    sentences = [s.strip() for s in sentences if len(s.strip()) > 20]

    if not sentences:
        return {
            "answer": "Text was detected, but no meaningful sentences could be extracted.",
            "confidence": 0.25,
            "confidence_level": "Low (poor text quality)"
        }

    q_emb = model.encode(question, convert_to_tensor=True)
    sent_embs = model.encode(sentences, convert_to_tensor=True)

    similarities = util.cos_sim(q_emb, sent_embs)[0]

    top_k = min(4, len(sentences))
    top_indices = similarities.argsort(descending=True)[:top_k]

    relevant_sentences = [sentences[i] for i in top_indices]
    avg_score = float(similarities[top_indices].mean())

    confidence = round(max(0.3, min(avg_score, 1.0)), 2)

    return {
        "answer": " ".join(relevant_sentences),
        "confidence": confidence,
        "confidence_level": confidence_level(confidence)
    }