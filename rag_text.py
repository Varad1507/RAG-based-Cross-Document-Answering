from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_text_splitters import RecursiveCharacterTextSplitter
from pypdf import PdfReader
import os

DB_PATH = "faiss_index"

embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

def ingest_pdf(path: str):

    reader = PdfReader(path)
    docs = []

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=600,
        chunk_overlap=100
    )

    for page_num, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        if not text.strip():
            continue

        chunks = splitter.split_text(text)

        for chunk in chunks:
            docs.append({
                "text": chunk,
                "metadata": {
                    "source": os.path.basename(path),
                    "page": page_num
                }
            })

    if not docs:
        return

    if os.path.exists(DB_PATH):
        db = FAISS.load_local(
            DB_PATH,
            embeddings,
            allow_dangerous_deserialization=True
        )
        db.add_texts(
            [d["text"] for d in docs],
            metadatas=[d["metadata"] for d in docs]
        )
    else:
        db = FAISS.from_texts(
            [d["text"] for d in docs],
            embeddings,
            metadatas=[d["metadata"] for d in docs]
        )

    db.save_local(DB_PATH)

def retrieve_text(query: str):

    if not os.path.exists(DB_PATH):
        return {
            "answer": "No documents have been uploaded yet.",
            "confidence": 0.0,
            "sources": []
        }

    db = FAISS.load_local(
        DB_PATH,
        embeddings,
        allow_dangerous_deserialization=True
    )

    results = db.similarity_search_with_score(query, k=5)

    if not results:
        return {
            "answer": "No relevant information found in uploaded documents.",
            "confidence": 0.0,
            "sources": []
        }

    answer_sentences = []
    seen = set()
    sources = set()
    scores = []

    for doc, score in results:
        scores.append(float(score))

        meta = doc.metadata or {}
        src = meta.get("source", "Unknown")
        page = meta.get("page", "?")
        sources.add(f"{src} (Page {page})")

        sentences = doc.page_content.split(".")
        for s in sentences:
            s = s.strip()
            if len(s) > 30 and s.lower() not in seen:
                answer_sentences.append(f"• {s}")
                seen.add(s.lower())

    if not scores:
        return {
            "answer": "No relevant information found in uploaded documents.",
            "confidence": 0.0,
            "sources": []
        }

    avg_score = sum(scores) / len(scores)

    confidence = round(1 / (1 + avg_score), 2)

    if confidence < 0.35:
        return {
            "answer": "No sufficient evidence found in the uploaded documents to answer this question.",
            "confidence": confidence,
            "sources": []
        }

    return {
        "answer": "\n".join(answer_sentences),
        "confidence": confidence,
        "sources": list(sources)
    }
