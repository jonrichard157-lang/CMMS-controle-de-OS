from test_ativos import ATIVO_VALIDO01, ATIVO_VALIDO02
def test_criar_ordem(client):
    # preparar
    resposta_ativo = client.post("/ativos", json=ATIVO_VALIDO01)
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

def test_plano_de_outro_ativo(client):
    response = client.post("/ativos", json= ATIVO_VALIDO01)
    ativo_a_id = response.json()["id"]
    response = client.post("/ativos", json= ATIVO_VALIDO02)
    ativo_b_id = response.json()["id"]
    response_plano = client.post("/planos", json={
        "ativo_id": ativo_a_id,
        "descricao": "eixo do redutor quebrado",
        "tipo_gatilho": "dias" ,
        "intervalo": 30 ,
    })
    assert response_plano.status_code == 201
    plano_id = response_plano.json()["id"]

    response = client.post("/ordens", json={
        "ativo_id": ativo_b_id,
        "plano_manutencao_id":plano_id, 
        "tipo": "corretiva",
        "descricao": "eixo do redutor quebrado",
    })
    assert response.status_code == 409

