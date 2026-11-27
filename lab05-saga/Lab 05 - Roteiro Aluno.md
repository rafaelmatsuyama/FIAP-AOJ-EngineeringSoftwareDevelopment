# Lab 05 - Orquestração SAGA & Transações Compensatórias

**Curso / Disciplina:** MBA em Engenharia de Software (AOJ) — Engineering Software Development (ESD)  
**Ambiente:** GitHub Codespaces (Linux DevContainer) ou Local (Python 3.11+)  
**Linguagem / Stack:** Python 3.11+ / `pytest-bdd` / Gherkin / SAGA Pattern  
**Duração Estimada:** 30 minutos (20 min Missão + 10 min Masterclass)

---

## 🎯 Objetivo do Lab

Em um banco de dados monolítico, garantimos atomicidade via `COMMIT / ROLLBACK` (**ACID**). Em arquiteturas de microserviços (*Database per Service*), transações distribuídas não possuem *rollback* automático.

Neste laboratório, o orquestrador [`SagaOrchestrator`](saga_service.py) cobra o cartão do cliente via `PaymentAPI`, mas o serviço de `InventoryAPI` falha com `InventoryUnavailableError` (Erro 500). Sem uma **Transação Compensatória (SAGA)**, o cliente fica com o dinheiro cobrado sem receber o produto.

Ao final deste laboratório, você será capaz de:
1. Diagnosticar falhas parciais e inconsistências distribuídas em fluxos multi-serviço.
2. Implementar uma **Transação Compensatória** orquestrada tratando explicitamente `InventoryUnavailableError`.
3. Tratar o cenário crítico de **falha dupla** (quando até o estorno falha — *Dead Letter Queue* / intervenção manual).
4. Validar a consistência eventual com **`pytest`** (`pytest-bdd`).

**Critério de Sucesso:** Executar `pytest test_saga.py -v` e obter **100% de sucesso (1 passed)** garantindo o status final `"CANCELLED_WITH_REFUND"`.

---

## 📋 Pré-requisitos & Materiais

* Acesso ao repositório no GitHub Codespaces ou ambiente Python 3.11+ com `requirements.txt` instalado.
* Arquivos fornecidos neste laboratório:
  * [`saga_service.py`](saga_service.py): `PaymentAPI`, `InventoryAPI` e `SagaOrchestrator` sem compensação.
  * [`saga.feature`](saga.feature): Cenário BDD exigindo `"CANCELLED_WITH_REFUND"` após falha de estoque.
  * [`test_saga.py`](test_saga.py): Steps BDD que capturam exceções não tratadas como `"UNHANDLED_ERROR"`.

---

## 🚀 Passo a Passo Guiado

### Passo 1: Setup e Baseline *Red* (Dinheiro Preso)

1. Abra o terminal integrado (`Ctrl + ~` ou `Ctrl + J`) e navegue até a pasta do Lab 05:
   ```bash
   cd lab05-saga
   ```
2. Execute a suíte BDD inicial e observe a inconsistência:
   ```bash
   pytest test_saga.py -v
   ```

#### Saída Esperada no Terminal:
```text
test_saga.py::test_saga_compensation FAILED                              [100%]
AssertionError: Expected CANCELLED_WITH_REFUND but got UNHANDLED_ERROR
```

*`PaymentAPI.charge` foi executado com sucesso, mas `InventoryAPI.reserve` lançou `InventoryUnavailableError`, encerrando o fluxo sem estornar o cliente.*

---

### Passo 2: Implementando a Orquestração Compensatória (`SagaOrchestrator`)

1. Abra [`saga_service.py`](saga_service.py) e substitua o método `process_full_order` dentro de `SagaOrchestrator` para capturar `InventoryUnavailableError` e acionar o estorno compensatório:

```python
    def process_full_order(
        self,
        order_id: str,
        amount: float,
        product_id: str,
    ) -> dict[str, str]:
        """Execute payment and inventory steps with compensating refund."""
        print(f"\n[SAGA] Starting processing for order {order_id}...")

        # Step 1: Charge customer (if this fails, nothing was charged yet)
        self.payment_api.charge(order_id, amount)

        # Step 2: Attempt inventory reservation with compensating rollback
        try:
            self.inventory_api.reserve(order_id, product_id)
            return {"status": "FULL_SUCCESS"}
        except InventoryUnavailableError as exc:
            print(f"[SAGA] Critical inventory failure detected: {exc}")
            print("[SAGA] Starting Compensating Transaction (Refund)...")
            refund_result = self.payment_api.refund(order_id, amount)

            if refund_result["status"] == "REFUNDED":
                return {
                    "status": "CANCELLED_WITH_REFUND",
                    "reason": "Out of stock",
                }
            # Worst-case scenario: refund also failed (requires DLQ/alerting)
            return {
                "status": "FATAL_INCONSISTENCY",
                "reason": "Refund failed",
            }
```

---

### Passo 3: Validação Final (Estado *Green*)

Execute os testes BDD:

```bash
pytest test_saga.py -v
```

#### Saída Esperada no Terminal:
```text
test_saga.py::test_saga_compensation PASSED                              [100%]

1 passed in 0.03s
```

---

### 🧠 Desafio Reflexivo (Masterclass)
1. **Orquestração vs. Coreografia:** Aqui usamos um **Orquestrador** central (`SagaOrchestrator`). Como esse mesmo fluxo funcionaria por **Coreografia** (eventos em broker como Kafka/RabbitMQ), e qual abordagem evita um ponto único de acoplamento?
2. **Idempotência no Estorno:** Se a rede falhar logo após `PaymentAPI.refund` processar o estorno e o orquestrador retentar a compensação, como uma **Idempotency Key** evita devolver o valor em dobro ao cliente?
