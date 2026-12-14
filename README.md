# AI Customer Support Copilot: Retrieval-Augmented FAQ Assistant 

**Core Conclusion:**
A retrieval-augmented FAQ assistant that instructs Google Gemini to answer from entries retrieved with BigQuery Vector Search, and to decline when the answer isn't there.

---

## 1. Executive Framework (SCQA)

### Situation
In the Multifinance sector, customer support teams handle a massive volume of complex inquiries daily. Customers expect instant and accurate information regarding loan requirements, interest rates, and payment procedures.

### Complication
Traditional automation tools face three critical failures in this environment:
1.  **Hallucinations:** Standard AI often "makes up" answers when it is unsure, creating significant legal and financial risks.
2.  **Resource Inefficiency:** Human agents spend time answering the same basic FAQ questions repeatedly.
3.  **Context Loss:** Chatbots without conversation history cannot use previous questions in a conversation, forcing customers to repeat themselves.

### Question
How can we build an automated support system that keeps answers grounded in official documents, maintains conversation context, and runs on the cloud?

### Answer
The solution is a **Retrieval-Augmented Generation (RAG)** system built on Google Cloud Platform. It retrieves FAQ entries before answering and gives them to the model as context. This reduces the risk of made-up answers but does not remove it.

---

## 2. Supporting Logic & Features

### I. Factual Grounding
The AI is strictly instructed to answer **only** based on the context retrieved from the database. If the information is not in the documents, the AI is instructed to politely decline rather than guess.
*   **Tech:** Google Gemini 2.5 Flash + BigQuery Vector Search.

### II. Real-time User Experience (Streaming)
To provide a natural and fast experience, the system uses "Typewriter Streaming." Users see the answer appearing word-by-word in real-time, reducing the perceived wait time.
*   **Tech:** FastAPI StreamingResponse + JSON Lines.

### III. Operational Transparency (Trace AI Thought)
To build trust with both staff and customers, the UI includes a "Trace AI" feature. This lets users see the FAQ entries retrieved for each answer.
*   **Tech:** Streamlit Expander + Metadata retrieval.

---

## 3. Implementation & Operations

### High-Level Architecture
*   **Backend:** A stateless FastAPI service that handles AI logic and BigQuery communication.
*   **Frontend:** A modern Streamlit interface that manages user sessions and chat history.
*   **Cloud Infrastructure:** Both services are containerized and deployed to Google Cloud Run, which scales them automatically. The provided build configuration allows unauthenticated access to both.

### Quick Deployment
Deploy both the Backend and Frontend to Google Cloud with a single command:
```bash
gcloud builds submit --config cloudbuild.yaml .
```

### Required Configuration
Ensure the following variables are set in your environment or Cloud Run settings:
*   `PROJECT_ID`: Your Google Cloud Project ID.
*   `LOCATION`: `us-central1` (Required for specific AI model availability).
*   `BACKEND_URL`: The URL of your deployed Backend service.

---
