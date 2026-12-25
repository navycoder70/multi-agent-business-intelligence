from fastapi.testclient import TestClient
from main import app, validate, supervisor, END

client = TestClient(app)


def test_preview():
    s = client.post("/review",json={"city":"Ankara"}).json()
    assert s["valid"] and "report" not in s
    assert s["changes"]["Denim"] == -240
    assert s["forecasts"]["Denim"] == 330
    assert s["bars"][0] == 925


def test_release():
    r = client.post("/review",json={"city":"İzmir","approve":True}).json()
    assert r["report"] == {"city":"İzmir","declining":["Outdoor"],"july_estimate":780,"q2_units":2338}


def test_invalid():
    s = client.post("/review",json={"city":"Ankara"}).json()
    s["forecasts"]["Basic"] += 1
    assert supervisor({**validate(s),"approve":True}) == END
    assert client.post("/review",json={"city":"X"}).status_code == 422
