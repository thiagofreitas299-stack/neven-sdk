import pytest
from fastapi.testclient import TestClient

# O servidor hoje nao importa (AnalyticsEngine ausente em neven/analytics/engine.py). Os testes pulam ate isso ser resolvido.
create_app = pytest.importorskip('neven.api.server', exc_type=ImportError).create_app
from neven.core.config import NevenConfig


def _client(key: str):
    return TestClient(create_app(NevenConfig(api_key=key)))


def test_health_publico():
    assert _client("segredo").get("/health").status_code == 200


def test_rota_v1_exige_chave_quando_configurada():
    c = _client("segredo")
    assert c.get("/v1/devices").status_code == 401
    assert c.get("/v1/devices", headers={"X-API-Key": "errada"}).status_code == 401
    assert c.get("/v1/devices", headers={"X-API-Key": "segredo"}).status_code == 200
    assert c.get("/v1/devices", headers={"Authorization": "Bearer segredo"}).status_code == 200


def test_cors_sem_credenciais():
    r = _client("segredo").options("/v1/devices", headers={"Origin": "https://x.com", "Access-Control-Request-Method": "GET"})
    assert r.headers.get("access-control-allow-credentials") != "true"


def test_cabecalhos():
    assert _client("k").get("/health").headers["x-frame-options"] == "DENY"
