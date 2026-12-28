from test_ativos import ATIVO_VALIDO
def test_criar_ordem(client):
    # preparar
    resposta_ativo = client.post("/ativos", json=ATIVO_VALIDO)
    ativo_id = resposta_ativo.json()["id"]

    # agir
    response = client.post("/ordens", json={
        "ativo_id": ativo_id,
        "tipo": "corretiva",
        "descricao": "Eixo do redutor quebrado",
    })

    # conferir
    assert response.status_code == 201
    assert response.json()["status"] == "aberta"

def test_buscar_ordem_inexistente(client):
    response = client.get("/ordens/999")
    assert response.status_code == 404

def test_criar_ordem_ativo_inexistente(client):
    response = client.post("/ordens", json={
        "ativo_id": 999,
        "tipo": "corretiva",
        "descricao": "Eixo do redutor quebrado",
    })
    assert response.status_code == 404