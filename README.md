# CMMS – Controle de OS

API de gestão de manutenção industrial (CMMS) para ativos, planos preventivos e ordens de serviço.

## O problema

Trabalhando com manutenção industrial, vi que nem sempre é fácil saber quando uma máquina passou pela última manutenção, se teve algum desvio recente ou como um problema foi resolvido. Muitas vezes essa solução fica só na cabeça do colaborador que a executou. Este sistema guarda esse histórico num banco de dados, para que as próximas manutenções corretivas e preventivas partam do que já se sabe sobre cada ativo.

## Funcionalidades

- ✅ Cadastro de ativos com tag única, criticidade, status e horímetro
- ✅ Planos de manutenção preventiva por intervalo em dias ou por horímetro
- ✅ Tarefas de cada plano, em ordem de execução
- ✅ Testes automatizados com banco isolado
- ✅ Documentação interativa no `/docs`, com as rotas agrupadas
- 🔜 Ordens de serviço e apontamento de parada
- 🔜 Geração automática de OS preventiva
- 🔜 Indicadores (MTBF, MTTR, disponibilidade, backlog)
- 🔜 Interface web

## Stack e por quê

| Camada | Tecnologia | Por quê |
|---|---|---|
| API | FastAPI | Validação automática com Pydantic e documentação Swagger gerada sozinha |
| Banco | PostgreSQL 17 | Relacional, com integridade garantida por chaves estrangeiras e UNIQUE |
| Driver | pg8000 | Python puro; o Windows (Smart App Control) bloqueava as DLLs do psycopg |
| ORM / migrações | SQLAlchemy 2 + Alembic | Histórico versionado do esquema do banco, sem SQL manual de criação |
| Ambiente | Docker Compose | O banco sobe com um comando, igual em qualquer máquina |
| Testes | pytest | Testes das rotas num banco de teste separado |

## Arquitetura

```mermaid
erDiagram
    ATIVO ||--o{ PLANO_MANUTENCAO : possui
    PLANO_MANUTENCAO ||--o{ TAREFA_PLANO : contem
```

```
backend/
├── app/
│   ├── main.py        # rotas da API
│   ├── models.py      # tabelas (SQLAlchemy)
│   ├── schemas.py     # entrada/saída da API (Pydantic)
│   ├── database.py    # conexão e sessão do banco
│   └── config.py      # leitura do .env
├── alembic/           # migrações do banco
└── tests/
    ├── conftest.py    # banco de teste e fixture client
    ├── test_health.py
    └── test_ativos.py
docker-compose.yml     # PostgreSQL
.env.example           # modelo das variáveis de ambiente
```

## Como rodar localmente

Pré-requisitos: Python 3.12+, Docker Desktop e Git.

```bash
# 1. Clonar
git clone https://github.com/jonrichard157-lang/CMMS-controle-de-OS.git
cd CMMS-controle-de-OS

# 2. Variáveis de ambiente
cp .env.example .env          # Windows PowerShell: Copy-Item .env.example .env

# 3. Subir o banco
docker compose up -d

# 4. Ambiente Python
cd backend
python -m venv .venv
source .venv/bin/activate     # Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt

# 5. Criar as tabelas
python -m alembic upgrade head

# 6. Rodar a API
uvicorn app.main:app --reload
```

Abra http://localhost:8000/docs. O `GET /health` deve responder `{"status": "healthy"}`.

## Rodando os testes

Os testes usam um banco separado (`cmms_test`), criado e apagado a cada teste, e nunca tocam os dados reais.

```bash
# 1. Criar o banco de teste (uma vez só)
docker compose exec db psql -U cmms -c "CREATE DATABASE cmms_test;"

# 2. Conferir TEST_DATABASE_URL no .env (veja o .env.example)

# 3. Rodar, de dentro de backend/
python -m pytest -v
```

Os testes cobrem: `/health`, criação de ativo (201), tag duplicada (409), ativo inexistente (404) e plano com ativo inexistente (404).

## Exemplo de uso

`POST /ativos`

```json
{
  "tag": "MT-001",
  "fabricante": "WEG",
  "descricao": "Motor Trifásico",
  "localizacao": "Sala de Máquinas",
  "status": "em_funcionamento",
  "criticidade": "critica",
  "horimetro_atual": 0.0
}
```

Resposta `201 Created`: o ativo criado, com o `id` gerado pelo banco.

Tentar cadastrar `MT-001` de novo retorna `409 Conflict`.

## Decisões técnicas

- **Status e criticidade como Enum gravado como texto, e não como tabela separada.** Os valores são fixos e fazem parte da regra de negócio, e uma tabela só traria joins sem ganho. Gravar texto, e não número, deixa o banco legível em consultas diretas.
- **Tag duplicada tratada pelo banco (UNIQUE) e convertida em 409.** Checar antes de inserir tem condição de corrida. Deixar o banco garantir e capturar o `IntegrityError` é mais seguro.
- **Horímetro em `Decimal`, e não `float`,** para evitar erros de arredondamento em valores acumulados.
- **Banco de teste separado, com override do `get_db`.** Cada teste começa com o banco vazio e não depende da ordem dos outros.
- **`/health` consulta o banco e responde 503 se ele estiver fora do ar.** Assim o serviço de hospedagem sabe que a API não está saudável, em vez de receber um 200 enganoso.

### Nota para Windows

Use `python -m alembic` e `python -m pytest` no lugar de `alembic` e `pytest`. O Smart App Control do Windows bloqueia os executáveis instalados no venv, e chamar pelo `python -m` evita o bloqueio.

## Roadmap

- [x] CRUD de ativos
- [x] Planos de manutenção e tarefas
- [x] Testes automatizados
- [ ] Ordens de serviço e apontamento de parada
- [ ] Gerador diário de OS preventiva
- [ ] Indicadores de manutenção
- [ ] Interface web (Next.js)
- [ ] Deploy com CI no GitHub Actions

## Autor

**João Ricardo Ribeiro da Silva**
Eletrotécnico migrando para desenvolvimento backend
[LinkedIn](https://www.linkedin.com/in/joao15)
