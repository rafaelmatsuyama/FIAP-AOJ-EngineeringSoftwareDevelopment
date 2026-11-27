# Lab 04 - Resiliência, Timeout Budgets & Circuit Breaker (Tenacity)

**Curso / Disciplina:** MBA em Engenharia de Software (AOJ) — Engineering Software Development (ESD)  
**Ambiente:** GitHub Codespaces (Linux DevContainer) ou Local (Python 3.11+)  
**Linguagem / Stack:** Python 3.11+ / `tenacity` / `requests` / `responses` / `pytest-bdd` / `ruff`  
**Duração Estimada:** 30 minutos (20 min Missão + 10 min Masterclass)

---

## 🎯 Objetivo do Lab

Neste laboratório, você enfrentará um dos problemas mais críticos em Sistemas Distribuídos: a **Falha em Cascata (*Cascading Failure*)**.

O serviço [`CheckoutService`](checkout_service.py) depende de uma API externa de **Anti-Fraude**. Quando esse parceiro sofre degradação de latência (ex: 10s por chamada), requisições sem **Timeout Budget** adequado prendem *threads/workers*, esgotam conexões e derrubam todo o serviço de checkout.

Ao final deste laboratório, você será capaz de:
1. Diagnosticar o impacto de timeouts permissivos (`timeout=30`) usando simulação determinística de latência com `responses.add_callback` e `time.sleep()`.
2. Configurar **Timeout Budgets**, **Retries com Exponential Backoff** e **Fallback** via `tenacity` (`@retry`).
3. Aplicar a regra de **escopo global** para funções de `retry_error_callback` em decorators de métodos Python.
4. Validar o SLA de falha rápida (`< 1.0s`) e degradação graciosa (`"MANUAL_REVIEW"`) com **`pytest`** e **`ruff`**.

**Critério de Sucesso:** Executar `pytest test_checkout.py -v` e obter **100% de sucesso (1 passed)** em menos de `1.0s` após implementar o escudo de resiliência.

---

## 📋 Pré-requisitos & Materiais

* Acesso ao repositório no GitHub Codespaces ou ambiente Python 3.11+ com `requirements.txt` instalado.
* Arquivos fornecidos neste laboratório:
  * [`checkout_service.py`](checkout_service.py): Serviço legado vulnerável com `timeout=30`.
  * [`resilience.feature`](resilience.feature): Especificação BDD exigindo resposta `< 1.0s` e status `"MANUAL_REVIEW"`.
  * [`test_checkout.py`](test_checkout.py): Steps BDD usando `responses.add_callback` para simular atraso de rede real.

---

## 🚀 Passo a Passo Guiado

### Passo 1: Setup e Baseline *Red* (O Caos Instalado)

1. Abra o terminal integrado (`Ctrl + ~` ou `Ctrl + J`) e navegue até a pasta do Lab 04:
   ```bash
   cd lab04-resiliencia
   ```
2. Execute a suíte BDD inicial e observe o travamento simulado:
   ```bash
   pytest test_checkout.py -v
   ```

#### Saída Esperada no Terminal:
```text
test_checkout.py::test_antifraud_resilience FAILED                       [100%]
AssertionError: System too slow: 2.005s
```

> [!NOTE]
> Em [`test_checkout.py`](test_checkout.py), o callback `responses.add_callback` verifica o parâmetro `timeout` enviado pelo `requests.get`. Enquanto `checkout_service.py` usar `timeout=30`, o servidor simulado dorme `2.0s` (`time.sleep(2.0)`) e retorna `200 OK`, violando tanto o SLA (`< 1.0s`) quanto o fallback esperado.

---

### Passo 2: Entendendo o Orçamento de Latência (*Timeout Budget*)

Antes de codificar, faça a conta do SLA exigido pelo cenário em [`resilience.feature`](resilience.feature) (`< 1.0s`):

* Se usarmos `3` tentativas (`stop_after_attempt(3)`) com `timeout=0.2s` por tentativa:
  * Pior caso de rede: `3 × 0.2s = 0.60s`.
* Somando um *Exponential Backoff* curto (`wait_exponential(multiplier=0.05, min=0.05, max=0.2)`):
  * Espera entre tentativa 1→2 (`0.05s`) + tentativa 2→3 (`0.10s`) = `0.15s`.
* **Orçamento Total Máximo:** `0.60s + 0.15s = 0.75s` (abaixo do limite de `1.0s` mesmo com *jitter* de CPU!).

> [!WARNING]
> Se você configurar `timeout=0.5s` com `3` tentativas, o pior caso passa para `1.70s` e o teste continuará falhando por estouro de SLA!

---

### Passo 3: Implementando Timeout, Exponential Backoff & Fallback (`tenacity`)

1. **No topo de `checkout_service.py` (escopo global, acima da classe):**
   Defina as constantes de orçamento, importe `tenacity` e declare a função de *Fallback*.

   > [!IMPORTANT]
   > **Regra de Escopo Global no `tenacity`:** Funções passadas em `retry_error_callback=...` no decorator `@retry` de um método **devem** ser definidas fora da classe (escopo de módulo). Durante a definição da classe, métodos internos ainda não estão ligados (*bound*), o que causaria `NameError` ou erro de assinatura.

   ```python
   import requests
   from tenacity import RetryCallState, retry, stop_after_attempt, wait_exponential

   DEFAULT_ANTIFRAUD_URL = "http://localhost:8080/v1/validate"
   FAST_TIMEOUT_SECONDS = 0.2


   def safe_fallback(retry_state: RetryCallState) -> dict[str, str | int]:
       """Return a safe degraded response when Anti-Fraud retries are exhausted."""
       _ = retry_state
       print("!!! ALERT: Anti-Fraud unstable. Triggering Safe Fallback !!!")
       return {
           "status": "MANUAL_REVIEW",
           "code": 202,
           "message": "Payment received. Queued for manual review due to partner instability.",
       }
   ```

2. **Decore `process_payment` dentro de `CheckoutService`:**
   ```python
   @retry(
       stop=stop_after_attempt(3),
       wait=wait_exponential(multiplier=0.05, min=0.05, max=0.2),
       retry_error_callback=safe_fallback,
   )
   def process_payment(
       self,
       transaction: dict[str, str | float],
   ) -> dict[str, str | int]:
       """Process payment with fail-fast timeout, retries, and safe fallback."""
       _ = transaction
       response = requests.get(
           self.antifraud_url,
           timeout=FAST_TIMEOUT_SECONDS,
       )
       return response.json()
   ```

---

### Passo 4: Validação Final (Estado *Green* & Linter)

Execute os testes e o linter para comprovar o ciclo *Red -> Green*:

```bash
pytest test_checkout.py -v
ruff check .
```

#### Saída Esperada no Terminal:
```text
test_checkout.py::test_antifraud_resilience PASSED                       [100%]

1 passed in 0.78s
All checks passed!
```

---

### 🧠 Desafio Reflexivo (Masterclass)
Neste lab usamos `@retry` com *Exponential Backoff* e `retry_error_callback` para mitigar falhas transitórias dentro de um orçamento `< 1.0s`. Em produção com alto tráfego, por que apenas `retry` ainda pode sobrecarregar o Anti-Fraude, e como um **Circuit Breaker com estado (`CLOSED` / `OPEN` / `HALF-OPEN`)** evita continuar disparando chamadas quando o parceiro já está fora do ar?
