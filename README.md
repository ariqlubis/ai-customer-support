# AI Customer Support Copilot

[![Tests](https://github.com/ariqlubis/ai-customer-support/actions/workflows/tests.yml/badge.svg)](https://github.com/ariqlubis/ai-customer-support/actions/workflows/tests.yml)

A chat assistant that answers customer questions in Indonesian from a company's own FAQ, and is told to decline when the FAQ has no answer. It remembers the conversation and shows which entries each answer came from.

**Stack:** Python, FastAPI, Streamlit, Gemini 2.5 Flash, Vertex AI embeddings, BigQuery Vector Search, Cloud Run, Terraform, Cloud Build

## The problem

Multi-finance support teams answer the same questions about loan requirements, interest and payments every day. A general chatbot can invent an answer, which is risky when the topic is someone's loan. This project grounds each answer in retrieved FAQ entries. That lowers the risk of made-up answers but does not remove it.

## How it works

```mermaid
flowchart LR
    U[Customer] --> S[Streamlit chat]
    S -- question + history --> A[FastAPI]
    A -- 1. rewrite follow-up --> G[Gemini 2.5 Flash]
    A -- 2. embed question --> E[Vertex AI embeddings]
    A -- 3. top 5 by cosine distance --> B[(BigQuery<br/>Vector Search)]
    A -- 4. answer from entries --> G
    A -- streamed answer + sources --> S
    F[data/faq.json] -- ingestion pipeline --> B
```

1. **Rewrite.** "What about that one?" can't be searched. If there is history, Gemini turns the question into a standalone one using the last three turns, and maps everyday words to the official terms.
2. **Retrieve.** The question is embedded and matched against the FAQ table.
3. **Answer.** Gemini gets only the retrieved entries as context, at temperature 0.2, with instructions to decline when they don't contain the answer.
4. **Stream.** The API sends the retrieved entries first, then the answer in chunks, as JSON Lines. The UI shows the entries in an expandable trace.

## Design choices

| Choice | Why |
|---|---|
| BigQuery Vector Search | Text and vectors live in one table, with no separate vector database to run |
| Stateless API | The client sends the history, so Cloud Run can add or remove instances freely |
| Different embedding task types for documents and questions | The model embeds a stored entry and a search query differently |
| Sources sent before the answer | Staff can check what an answer is based on |

## Run it

You need [uv](https://docs.astral.sh/uv/), the `gcloud` CLI, and a Google Cloud project with Vertex AI and BigQuery enabled.

```bash
uv sync
gcloud auth application-default login
echo "PROJECT_ID=your-project-id" > .env

# Create the BigQuery table
terraform -chdir=terraform init
terraform -chdir=terraform apply -var project_id=your-project-id \
  -target=google_bigquery_table.faq_table

# Embed the FAQ and load it. This replaces everything in the table.
uv run python pipeline/ingest_to_bigquery.py

uv run uvicorn app.main:app --port 8000          # API
uv run streamlit run ui/streamlit_app.py         # UI, in a second terminal
```

| Variable | Used by | Default |
|---|---|---|
| `PROJECT_ID` | API, ingestion | the author's project, so set your own |
| `LOCATION` | API, ingestion | `us-central1` |
| `BACKEND_URL` | UI | `http://127.0.0.1:8000` |

### Deploy

`cloudbuild.yaml` builds both images and deploys them to Cloud Run. It needs the Artifact Registry repository from `terraform/`.

```bash
gcloud builds submit --config cloudbuild.yaml .
```

Both services are deployed **without authentication**. Add authentication and rate limits before using this with real customers.

## Tests

```bash
uv run --with pytest --with httpx python -m pytest
```

The tests replace Google Cloud and Gemini with stand-ins, so they need no credentials. They cover the rewriting of follow-ups, what is retrieved and passed to the model, the streaming format, and that errors don't leak internal details.

## Limits

- Answer quality has not been measured yet. The next step is a labelled question set that scores retrieval and refusals.
- Declining relies on the model following its instructions. There is no distance threshold in code.
- The knowledge base is small: 50 FAQ entries in Indonesian.

## License

The code is under the [MIT License](LICENSE). The FAQ content in `data/` belongs to its source and is not covered.
