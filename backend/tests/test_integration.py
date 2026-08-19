"""Integration tests for REST API endpoints."""


def test_health_check(client):
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "ensemble" in data["models"]
    assert "bert" in data["models"]
    assert data["ensemble_components"]["vader"]["enabled"] is True


def test_root(client):
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_analyze_empty_query_fails(client):
    response = client.post("/analyze", json={"query": ""})
    assert response.status_code == 422


def test_analyze_invalid_url_fails(client):
    response = client.post("/analyze", json={"query": "https://example.com/post"})
    assert response.status_code == 400


def test_analyze_keyword_with_rss(client, monkeypatch):
    def mock_search(keyword, post_limit=5, comment_limit=100):
        return [
            "I love this product, amazing quality!",
            "Terrible experience, very disappointed.",
            "It is okay, nothing special.",
        ]

    from app.services import reddit_comment_service

    monkeypatch.setattr(
        reddit_comment_service.RedditCommentFetcher,
        "search_keyword",
        staticmethod(mock_search),
    )

    response = client.post("/analyze", json={"query": "ChatGPT"})
    assert response.status_code == 200
    data = response.json()
    assert data["input_type"] == "keyword"
    assert data["summary"]["total_comments"] == 3
    assert len(data["comments"]) == 3


def test_get_analysis_by_id(client, monkeypatch):
    def mock_search(keyword, post_limit=5, comment_limit=100):
        return ["Great news today!", "Bad news unfortunately."]

    from app.services import reddit_comment_service

    monkeypatch.setattr(
        reddit_comment_service.RedditCommentFetcher,
        "search_keyword",
        staticmethod(mock_search),
    )

    create = client.post("/analyze", json={"query": "Tesla"})
    analysis_id = create.json()["id"]

    response = client.get(f"/analyze/{analysis_id}")
    assert response.status_code == 200
    assert response.json()["id"] == analysis_id


def test_history(client, monkeypatch):
    def mock_search(keyword, post_limit=5, comment_limit=100):
        return ["Neutral comment here."]

    from app.services import reddit_comment_service

    monkeypatch.setattr(
        reddit_comment_service.RedditCommentFetcher,
        "search_keyword",
        staticmethod(mock_search),
    )

    client.post("/analyze", json={"query": "OpenAI"})
    response = client.get("/history?page=1&page_size=5")
    assert response.status_code == 200
    assert response.json()["total"] >= 1


def test_delete_history(client, monkeypatch):
    def mock_search(keyword, post_limit=5, comment_limit=100):
        return ["Sample text for deletion test."]

    from app.services import reddit_comment_service

    monkeypatch.setattr(
        reddit_comment_service.RedditCommentFetcher,
        "search_keyword",
        staticmethod(mock_search),
    )

    create = client.post("/analyze", json={"query": "India"})
    analysis_id = create.json()["id"]

    delete = client.delete(f"/history/{analysis_id}")
    assert delete.status_code == 200

    again = client.get(f"/analyze/{analysis_id}")
    assert again.status_code == 404
