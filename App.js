import { useState } from "react";
import API from "./api";
import "./App.css";

function App() {
  const [pdfFile, setPdfFile] = useState(null);
  const [pdfQuestion, setPdfQuestion] = useState("");
  const [pdfAnswer, setPdfAnswer] = useState("");

  const [imgFile, setImgFile] = useState(null);
  const [imgQuestion, setImgQuestion] = useState("");
  const [imgMessages, setImgMessages] = useState([]);

  const uploadPDF = async () => {
    if (!pdfFile) {
      alert("Please select a PDF file");
      return;
    }

    const formData = new FormData();
    formData.append("file", pdfFile);

    try {
      await API.post("/upload", formData);
      alert("PDF uploaded and indexed successfully");
    } catch {
      alert("PDF upload failed");
    }
  };

  const askPDF = async () => {
    if (!pdfQuestion.trim()) return;

    try {
      const res = await API.post("/ask", { question: pdfQuestion });
      setPdfAnswer(res.data.answer || "No answer returned");
    } catch {
      setPdfAnswer("❌ Error fetching PDF answer");
    }
  };

  const askImage = async () => {
    if (!imgFile) {
      alert("Please upload an image first");
      return;
    }
    if (!imgQuestion.trim()) return;

    const formData = new FormData();
    formData.append("image", imgFile);
    formData.append("question", imgQuestion);

    setImgMessages((prev) => [
      ...prev,
      { type: "user", text: imgQuestion },
    ]);

    setImgQuestion("");

    try {
      const res = await API.post("/ask-image", formData);

      setImgMessages((prev) => [
        ...prev,
        { type: "bot", text: res.data.answer },
      ]);
    } catch {
      setImgMessages((prev) => [
        ...prev,
        { type: "bot", text: "❌ Error fetching image answer" },
      ]);
    }
  };

  return (
    <div className="page">
      <h1 className="title">Multimodal Question Answering System</h1>

      <div className="dashboard">
        <div className="panel">
          <h2>📄 PDF Question Answering</h2>

          <input
            type="file"
            accept=".pdf"
            onChange={(e) => setPdfFile(e.target.files[0])}
          />

          <button className="secondary" onClick={uploadPDF}>
            Upload PDF
          </button>

          <textarea
            placeholder="Ask a question about the PDF..."
            value={pdfQuestion}
            onChange={(e) => setPdfQuestion(e.target.value)}
          />

          <button className="primary" onClick={askPDF}>
            Ask PDF
          </button>

          <div className="answer-box">
            {pdfAnswer || "PDF answer will appear here..."}
          </div>
        </div>

        <div className="panel">
          <h2>🖼 Image Question Answering</h2>

          <input
            type="file"
            accept="image/*"
            onChange={(e) => {
              setImgFile(e.target.files[0]);
              setImgMessages([]); // reset history when new image uploaded
            }}
          />

          <textarea
            placeholder="Ask a question about the image..."
            value={imgQuestion}
            onChange={(e) => setImgQuestion(e.target.value)}
          />

          <button className="primary" onClick={askImage}>
            Ask Image
          </button>

          <div className="answer-box">
            {imgMessages.length === 0 && "Ask questions about the image..."}
            {imgMessages.map((m, i) => (
              <div key={i} className={`msg ${m.type}`}>
                <strong>{m.type === "user" ? "Q:" : "A:"}</strong> {m.text}
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}

export default App;
