import requests

API = "http://localhost:8000"

def test_upload_and_optimize():
    with open("test_sample_graph.json", "rb") as f:
        files = {"file": ("test.json", f, "application/json")}
        r1 = requests.post(f"{API}/upload-graph", files=files)
        assert r1.status_code == 200
        info = r1.json()
        assert info["restaurant_node"] == "R"
        assert len(info["customer_nodes"]) == 3
    r2 = requests.post(f"{API}/optimize-route", params={"solver": "held-karp"})
    assert r2.status_code == 200
    out = r2.json()
    print("Held-Karp output:", out)
    assert "route" in out and out["cost"] >= 0
    r3 = requests.post(f"{API}/optimize-route", params={"solver": "nn2opt"})
    assert r3.status_code == 200
    out2 = r3.json()
    print("NN+2Opt output:", out2)
    assert "route" in out2 and out2["cost"] >= 0

if __name__ == "__main__":
    test_upload_and_optimize()
    print("Test successful.")
