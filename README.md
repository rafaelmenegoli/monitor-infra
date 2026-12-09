# Monitor Infra

![CI](https://github.com/rafaelmenegoli/monitor-infra/actions/workflows/ci.yml/badge.svg)

Sistema de monitoramento de infraestrutura: agentes em Python coletam métricas das máquinas e as enviam para uma API. A API grava tudo no PostgreSQL, dispara alertas quando um limite é ultrapassado e os dados aparecem em um painel do Grafana.

![Painel Grafana](docs/grafana.png)

## Arquitetura

```mermaid
flowchart LR
    A[Agente Python<br/>psutil + asyncio] -->|POST /metrics| B[API FastAPI]
    B --> C[(PostgreSQL)]
    B -->|regras de limite| D[Alertas]
    D --> C
    C --> E[Grafana]
```

## Tecnologias

- **Python:** asyncio, httpx, psutil
- **API:** FastAPI, Pydantic, SQLAlchemy
- **Banco:** PostgreSQL 16
- **Infraestrutura:** Docker Compose, Grafana (painel provisionado por arquivo)
- **Qualidade:** pytest, Ruff, GitHub Actions

## Como rodar

Pré-requisitos: Python 3.12 ou superior, Docker e Git.

```bash
git clone https://github.com/rafaelmenegoli/monitor-infra.git
cd monitor-infra
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Configure as senhas:

```bash
cp .env.example .env
```

Edite o `.env` e troque `troque-esta-senha` pelas suas senhas. A senha do Postgres deve ser a mesma em `POSTGRES_PASSWORD` e em `DATABASE_URL`.

Suba o banco e o Grafana, e crie as tabelas:

```bash
docker compose up -d
python -m src.db.init_db
```

Em dois terminais separados, com o ambiente virtual ativo:

```bash
uvicorn src.api.main:app --reload
python -m src.agent.agent
```

O painel fica em http://localhost:3000/d/monitor-infra (usuário e senha do Grafana estão no `.env`). A documentação interativa da API fica em http://localhost:8000/docs.

## Endpoints

| Método | Rota | Descrição |
|--------|------|-----------|
| GET | `/health` | Verifica se a API está no ar |
| POST | `/metrics` | Recebe uma métrica de um agente |
| GET | `/metrics` | Lista métricas (`limit` e `host` opcionais) |
| GET | `/alerts` | Lista os alertas gerados |

## Alertas

A cada métrica recebida, a API compara CPU, memória e disco com limites configuráveis (padrão: 80%, 85% e 90%). Ao passar de um limite, grava um alerta. O mesmo host e métrica só geram novo alerta depois de 5 minutos, para não repetir a cada coleta.

Os limites mudam por variáveis de ambiente:

```bash
CPU_LIMIT=90 uvicorn src.api.main:app --reload
```

## Testes

```bash
python -m pytest -v
ruff check .
```

O GitHub Actions roda os dois a cada push.

## Próximos passos

- Notificação de alertas no Telegram
- API e agente em containers (um único `docker compose up`)
- Autenticação por token nos agentes
- Suporte a vários hosts no painel
