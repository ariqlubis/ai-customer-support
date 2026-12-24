import json
from pathlib import Path

FAQ_PATH = Path(__file__).parents[1] / "data" / "faq.json"


def history(turns):
    return [{"question": f"tanya {i}", "answer": f"jawab {i}"} for i in range(turns)]


def test_first_question_is_searched_as_written(rag_system, client):
    assert rag_system.contextualization_query("Berapa bunganya?") == "Berapa bunganya?"
    client.models.generate_content.assert_not_called()


def test_follow_up_is_rewritten_with_the_last_three_turns(rag_system, client):
    assert rag_system.contextualization_query("Kalau itu?", history(5)) == "pertanyaan mandiri"
    prompt = client.models.generate_content.call_args.kwargs["contents"]
    assert "Kalau itu?" in prompt
    assert "tanya 1" not in prompt
    assert all(f"tanya {i}" in prompt for i in (2, 3, 4))


def test_search_asks_for_the_configured_number_of_entries(rag_system):
    rag_system.generate_answer("Apa syaratnya?")
    sql = rag_system.bq_client.query.call_args.args[0]
    assert "top_k => 3" in sql
    assert "`test-project.faq_data.faqs`" in sql


def test_answer_is_generated_from_the_retrieved_entries(rag_system, client):
    stream, debug = rag_system.generate_answer("Apa syaratnya?")
    call = client.models.generate_content_stream.call_args.kwargs
    assert stream is client.models.generate_content_stream.return_value
    assert "KTP dan KK." in call["contents"]
    assert "Apa syaratnya?" in call["contents"]
    assert "Jangan mengarang data" in call["config"].system_instruction
    assert debug == {"retrieved_docs": ["[loan Q: Apa syaratnya? A: KTP dan KK.]"]}


def test_faq_file_matches_the_bigquery_schema():
    faqs = json.loads(FAQ_PATH.read_text(encoding="utf-8"))
    columns = {"id", "category", "question", "answer", "source", "language"}
    assert all(set(faq) <= columns for faq in faqs)
    assert all(faq["id"] and faq["question"] and faq["answer"] for faq in faqs)
    assert len({faq["id"] for faq in faqs}) == len(faqs)
