"""Page Réévaluation des temps (blueprint /reeval)."""


def test_reeval_dashboard_renders(client, logged_in):
    resp = client.get("/reeval/dashboard")
    assert resp.status_code == 200, resp.get_data(as_text=True)[:300]
    assert b"<html" in resp.data.lower()


def test_reeval_static_css_served(client, logged_in):
    resp = client.get("/reeval/dashboard")
    html = resp.get_data(as_text=True)
    import re
    hrefs = re.findall(r'href="(/reeval/[^"]+\.css)"', html)
    assert hrefs, "feuille de style absente"
    for href in hrefs:
        assert client.get(href).status_code == 200, href
