# Coffee Shop — Monorepo

Sistema de gerenciamento de pedidos para cafeteria com API REST (FastAPI) e frontend SPA (React + TypeScript).

## Estrutura do Projeto

```
.
├── api/          # Backend — FastAPI (Python 3.11+)
├── frontend/     # Frontend — React 18 + TypeScript + Vite
└── README.md
```

## API (Backend)

API REST para gerenciamento de pedidos com autenticação JWT, catálogo de produtos, criação de pedidos e controle de status.

### Setup

```bash
cd api
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

### Rodar

```bash
cd api
uvicorn app.main:app --reload
```

Disponível em `http://localhost:8000`. Docs em `http://localhost:8000/docs`.

### Testes

```bash
cd api
pytest
```

## Frontend

SPA em React que consome a API. Permite navegar no cardápio, gerenciar carrinho, fazer pedidos e (para gerentes) avançar status de pedidos.

### Setup

```bash
cd frontend
npm install
```

### Rodar

```bash
cd frontend
npm run dev
```

Disponível em `http://localhost:5173`. Proxy configurado para a API em `localhost:8000`.

### Testes

```bash
cd frontend
npm test
```

## Tokens de Teste

```bash
# Customer
export CUSTOMER_TOKEN="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJ1c2VyLTEyMyIsInJvbGUiOiJjdXN0b21lciJ9.A1Juj-tSoGBVRumXF5zwyGXz4hAFdiHEgnKTgL1GG94"

# Manager
export MANAGER_TOKEN="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJtYW5hZ2VyLTQ1NiIsInJvbGUiOiJtYW5hZ2VyIn0.Y5ReULr4oWS3JiSJ1CDHCBAz0JjSx7K393GMfxK_JnQ"
```
