ATIVO_VALIDO01 =  {"tag": "MT-001", "fabricante": "WEG", "descricao": "Motor Trifásico", "localizacao": "Sala de Máquinas", "status": "em_funcionamento", "criticidade": "critica", "horimetro_atual": 0.0}
ATIVO_VALIDO02 = {"tag": "MT-002", "fabricante": "ROSSI", "descricao": "Motor Trifásico", "localizacao": "Sala de Máquinas", "status": "em_funcionamento", "criticidade": "critica", "horimetro_atual": 0.1}
def test_criar_ativo(client):
    response = client.post("/ativos", json=ATIVO_VALIDO01)
    assert response.status_code == 201
    assert response.json() ["tag"] == ATIVO_VALIDO01["tag"]

def test_tag_duplicada(client):
    client.post("/ativos", json=ATIVO_VALIDO01)
    response = client.post("/ativos", json=ATIVO_VALIDO01)
    assert response.status_code == 409

def test_ativo_inexistente(client):
    response = client.get("/ativos/999")
    assert response.status_code == 404

def test_plano_ativo_inexistente(client):
    response = client.get("/ativos/999/planos")
    assert response.status_code == 404