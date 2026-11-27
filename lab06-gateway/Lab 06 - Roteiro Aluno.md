# Lab 06 - API Gateway, BFF Aggregation & Rate Limiting (`slowapi`)

**Curso / Disciplina:** MBA em Engenharia de Software (AOJ) — Engineering Software Development (ESD)  
**Ambiente:** GitHub Codespaces (Linux DevContainer) ou Local (Python 3.11+)  
**Linguagem / Stack:** Python 3.11+ / FastAPI / `httpx` / `slowapi` / `pytest` / `ruff`  
**Duração Estimada:** 30 minutos (20 min Missão + 10 min Masterclass)

---

## 🎯 Objetivo do Lab

Neste laboratório, você resolverá dois problemas clássicos na camada de borda utilizando **API Gateway** e o padrão **BFF (Backend-For-Frontend)** em [`gateway.py`](gateway.py):

1. **Latência Mobile (Chattiness):** Para montar a tela inicial, o aplicativo móvel precisa consultar múltiplos microserviços (`/users/me` e `/orders/recent`). Em redes 3G/4G, múltiplas idas e voltas aumentam latência e consumo de bateria.
2. **Abuso por Bots (DDoS / Scraping):** O endpoint público `/prices/list` não possui controle de vazão, permitindo que scripts automatizados sobrecarreguem o backend.

Ao final deste laboratório, você será capaz de:
1. Construir um endpoint agregador **BFF** (`GET /mobile-home`) com fan-out assíncrono paralelo via `httpx.AsyncClient` (`ASGITransport`) e `asyncio.gather`.
2. Configurar **Rate Limiting** por IP (`5/second`) com `slowapi`, retornando HTTP `429 Too Many Requests` ao detectar rajadas de acesso.
3. Validar contratos HTTP e proteção de borda com **`pytest`** (`TestClient`) e **`ruff`**.

**Critério de Sucesso:** Executar `pytest test_gateway.py -v` e obter **100% de sucesso (4 passed)** com `/mobile-home` retornando `200` e `/prices/list` bloqueando bots com `429`.

---

## 📋 Pré-requisitos & Materiais

* Acesso ao repositório no GitHub Codespaces ou ambiente Python 3.11+ com `requirements.txt` instalado.
* Arquivos fornecidos neste laboratório:
  * [`gateway.py`](gateway.py): API FastAPI com mocks de microserviços (`/users/me`, `/orders/recent`) e endpoint vulnerável (`/prices/list`).
  * [`test_gateway.py`](test_gateway.py): Suíte com 2 testes de contrato base (verdes) e 2 testes de missão (vermelhos).

---

## 🚀 Passo a Passo Guiado

### Passo 1: Setup e Baseline (*Red-Green*)

1. Abra o terminal integrado (`Ctrl + ~` ou `Ctrl + J`) e navegue até a pasta do Lab 06:
   ```bash
   cd lab06-gateway
   ```
2. Execute a suíte inicial para mapear o estado atual:
   ```bash
   pytest test_gateway.py -v
   ```

#### Saída Esperada no Terminal:
```text
test_gateway.py::test_users_me_endpoint_available PASSED                 [ 25%]
test_gateway.py::test_recent_orders_endpoint_available PASSED            [ 50%]
test_gateway.py::test_mobile_home_success FAILED                         [ 75%]
test_gateway.py::test_rate_limit_blocking FAILED                         [100%]

2 failed, 2 passed in 0.45s
```

*Os serviços internos respondem `200`, mas `/mobile-home` retorna `404` e `/prices/list` deixa passar todas as 10 chamadas sem bloquear.*

---

### Passo 2: Construindo o Agregador BFF (`/mobile-home`)

No topo de [`gateway.py`](gateway.py), importe `asyncio`, `time` e `httpx`, e implemente o endpoint `GET /mobile-home`:

```python
import asyncio
import time

import httpx
```

```python
@app.get("/mobile-home")
async def bff_mobile_home() -> dict[str, object]:
    """Aggregate user profile and recent orders in a single BFF response."""
    print("[GATEWAY] Aggregating mobile home payload...")

    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app),
        base_url="http://testserver",
    ) as internal_client:
        res_user, res_orders = await asyncio.gather(
            internal_client.get("/users/me"),
            internal_client.get("/orders/recent"),
        )

    return {
        "user": res_user.json(),
        "orders": res_orders.json()["items"],
        "gateway_timestamp": time.time(),
    }
```

> [!TIP]
> O uso de `httpx.ASGITransport(app=app)` permite que o `TestClient` execute as chamadas internas do BFF de forma 100% hermética em memória (sem depender de outro terminal rodando `uvicorn`), além de usar `asyncio.gather` para disparar as duas requisições em paralelo.

---

### Passo 3: Proteção de Borda com Rate Limiting (`slowapi`)

1. Adicione os imports e configure o `Limiter` logo após a criação de `app = FastAPI(...)` em `gateway.py`:
   ```python
   from fastapi import FastAPI, Request
   from slowapi import Limiter, _rate_limit_exceeded_handler
   from slowapi.errors import RateLimitExceeded
   from slowapi.util import get_remote_address

   limiter = Limiter(key_func=get_remote_address)
   app.state.limiter = limiter
   app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
   ```

2. Proteja o endpoint `/prices/list` com o limite de **`5/second`** (atenção: `slowapi` exige o parâmetro `request: Request` na assinatura):
   ```python
   @app.get("/prices/list")
   @limiter.limit("5/second")
   async def list_prices(request: Request) -> dict[str, list[float] | str]:
       """Return catalog prices protected by a 5 req/s IP rate limit."""
       _ = request
       return {"prices": [10.0, 20.0, 30.0], "status": "protected"}
   ```

---

### Passo 4: Validação Final (Estado *Green* & Linter)

Execute os testes e o linter:

```bash
pytest test_gateway.py -v
ruff check .
```

#### Saída Esperada no Terminal:
```text
test_gateway.py::test_users_me_endpoint_available PASSED                 [ 25%]
test_gateway.py::test_recent_orders_endpoint_available PASSED            [ 50%]
test_gateway.py::test_mobile_home_success PASSED                         [ 75%]
test_gateway.py::test_rate_limit_blocking PASSED                         [100%]

4 passed in 0.45s
All checks passed!
```

*(Opcional: para testar ao vivo no navegador, execute `uvicorn gateway:app --reload` e acesse `http://localhost:8000/docs`.)*

---

### 🧠 Desafio Reflexivo (Masterclass)
1. **Rate Limit Distribuído:** Por padrão, `Limiter(key_func=get_remote_address)` armazena contadores na memória RAM do processo. Se subirmos **5 réplicas** do Gateway atrás de um Load Balancer no Kubernetes, o que acontece com o limite de `5/second` e por que precisamos de um backend compartilhado como **Redis**?
2. **Degradação Parcial no BFF:** Se `/orders/recent` falhar ou estourar timeout enquanto `/users/me` respondeu `200`, o BFF deve derrubar a tela inteira com `500` ou retornar os dados do usuário com lista vazia e aviso de fallback?
