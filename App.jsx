import React, { useState } from "react";
import axios from "axios";
import "./App.css";

function App() {
  const [pdfFile, setPdfFile] = useState(null);
  const [pdfQuestion, setPdfQuestion] = useState("");
  const [pdfAnswer, setPdfAnswer] = useState("");

  const [imageFile, setImageFile] = useState(null);
  const [imageQuestion, setImageQuestion] = useState("");
  const [imageAnswer, setImageAnswer] = useState("");

  const uploadPDF = async () => {
    if (!pdfFile) return alert("Select a PDF first");

    const formData = new FormData();
    formData.append("file", pdfFile);

    await axios.post("http://127.0.0.1:8000/upload", formData);
    alert("PDF uploaded successfully");
  };

  const askPDF = async () => {
    const res = await axios.post("http://127.0.0.1:8000/ask", {
      question: pdfQuestion,
    });
    setPdfAnswer(res.data.answer);
  };

  const askImage = async () => {
    if (!imageFile) return alert("Select an image");

    const formData = new FormData();
    formData.append("image", imageFile);
    formData.append("question", imageQuestion);

    const res = await axios.post(
      "http://127.0.0.1:8000/ask-image",
      formData
    );
    setImageAnswer(res.data.answer);
  };

  return (
    <div className="page">
      <h1 className="title">📘 Multimodal Document QA</h1>
      <p className="subtitle">
        Upload PDFs or Images and ask detailed questions
      </p>

      <div className="dashboard">
        <div className="panel">
          <h2>📄 PDF Question Answering</h2>

          <input
            type="file"
            accept=".pdf"
            onChange={(e) => setPdfFile(e.target.files[0])}
          />
          <button onClick={uploadPDF}>Upload PDF</button>

          <textarea
            placeholder="Ask a question from the PDF..."
            value={pdfQuestion}
            onChange={(e) => setPdfQuestion(e.target.value)}
          />

          <button className="primary" onClick={askPDF}>
            Ask PDF
          </button>

          <div className="answer-box">
            <h3>Answer</h3>
            <div>{pdfAnswer}</div>
          </div>
        </div>

        <div className="panel">
          <h2>🖼️ Image Question Answering</h2>

          <input
            type="file"
            accept="image/*"
            onChange={(e) => setImageFile(e.target.files[0])}
          />

          <textarea
            placeholder="Ask a question about the image..."
            value={imageQuestion}
            onChange={(e) => setImageQuestion(e.target.value)}
          />

          <button className="primary" onClick={askImage}>
            Ask Image
          </button>

          <div className="answer-box">
            <h3>Answer</h3>
            <div>{imageAnswer}</div>
          </div>
        </div>
      </div>
    </div>
  );
}

export default App;
