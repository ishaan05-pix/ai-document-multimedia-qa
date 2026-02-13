from types import SimpleNamespace

from app.services import vector_service


class FakeQdrant:
    def __init__(self):
        self.created = False
        self.points = []

    def get_collections(self):
        return SimpleNamespace(collections=[])

    def create_collection(self, **kwargs):
        self.created = True

    def upsert(self, collection_name, points):
        self.points.extend(points)

    def search(self, **kwargs):
        return [
            SimpleNamespace(payload={"text": "hello", "start_time": 1.0, "end_time": 2.0, "chunk_index": 0}, score=0.99),
            SimpleNamespace(payload={"text": "hello", "start_time": 1.0, "end_time": 2.0, "chunk_index": 1}, score=0.98),
            SimpleNamespace(payload={"text": "", "start_time": 0.0, "end_time": 0.0, "chunk_index": 2}, score=0.1),
        ]

    def scroll(self, **kwargs):
        return (
            [
                SimpleNamespace(payload={"text": "b", "chunk_index": 1, "start_time": None, "end_time": None}),
                SimpleNamespace(payload={"text": "a", "chunk_index": 0, "start_time": None, "end_time": None}),
            ],
            None,
        )


def test_upsert_and_search(monkeypatch):
    fake = FakeQdrant()
    monkeypatch.setattr(vector_service, "client", fake)

    count = vector_service.upsert_chunks(
        chunks=[{"text": "t", "chunk_index": 0, "start_time": None, "end_time": None}],
        file_id="f1",
        media_kind="pdf",
        embed_function=lambda _: [0.1, 0.2],
    )

    assert count == 1
    hits = vector_service.search_similar_chunks("q", "f1", embed_fn=lambda _: [0.1, 0.2], limit=5)
    assert hits[0]["text"] == "hello"


def test_get_file_chunks_sorted(monkeypatch):
    fake = FakeQdrant()
    monkeypatch.setattr(vector_service, "client", fake)

    chunks = vector_service.get_file_chunks(file_id="f1", limit=10)
    assert chunks[0]["text"] == "a"
    assert chunks[1]["text"] == "b"


def test_find_topic_timestamps_filters(monkeypatch):
    monkeypatch.setattr(
        vector_service,
        "search_similar_chunks",
        lambda **kwargs: [
            {"text": "a", "start_time": 1.0, "end_time": 2.0},
            {"text": "b", "start_time": None, "end_time": None},
        ],
    )

    out = vector_service.find_topic_timestamps("f1", "topic", embed_fn=lambda _: [0.0], limit=5)
    assert len(out) == 1
    assert out[0]["text"] == "a"


class FakeQdrantQueryOnly:
    def get_collections(self):
        return SimpleNamespace(collections=[])

    def create_collection(self, **kwargs):
        return None

    def query_points(self, **kwargs):
        return SimpleNamespace(
            points=[
                SimpleNamespace(
                    payload={"text": "alpha beta", "start_time": None, "end_time": None, "chunk_index": 0},
                    score=0.2,
                ),
                SimpleNamespace(
                    payload={"text": "alpha topic beta", "start_time": None, "end_time": None, "chunk_index": 1},
                    score=0.15,
                ),
            ]
        )


def test_search_uses_query_points_fallback(monkeypatch):
    fake = FakeQdrantQueryOnly()
    monkeypatch.setattr(vector_service, "client", fake)

    out = vector_service.search_similar_chunks("topic", "f1", embed_fn=lambda _: [0.1], limit=2)
    assert len(out) == 2
    assert out[0]["text"] == "alpha topic beta"


def test_lexical_and_combined_score_edges():
    assert vector_service._lexical_score("", "some text") == 0.0
    assert vector_service._lexical_score("query", "") == 0.0
    combined = vector_service._combined_score("topic", "topic here", 0.5)
    assert combined > 0.5
