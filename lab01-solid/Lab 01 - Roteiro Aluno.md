# Lab 01 - Refatoração SOLID & Strategy Pattern (ThunderMegazord)

**Curso / Disciplina:** MBA em Engenharia de Software (AOJ) — Engineering Software Development (ESD)  
**Ambiente:** GitHub Codespaces (Linux DevContainer) ou Local (Python 3.11+)  
**Linguagem / Stack:** Python 3.11+ / `pytest` / `ruff` / `abc` (Strategy Pattern)  
**Duração Estimada:** 30 minutos

---

## 🎯 Objetivo do Lab

Neste laboratório, você assumirá o papel de Engenheiro(a) de Software Sênior em um cenário corporativo de processamento de pedidos críticos. Você herdou o módulo legado [`thundermegazord.py`](thundermegazord.py), uma clássica *God Class* que concentra validação, precificação, regras regionais, persistência e notificações no mesmo método — travando a evolução segura do time.

Ao final deste laboratório, você será capaz de:
1. Diagnosticar violações de **SRP (Single Responsibility Principle)**, **OCP (Open-Closed Principle)** e **DIP (Dependency Inversion Principle)**.
2. Extrair responsabilidades de infraestrutura/I/O (`OrderRepository`, `NotificationService`) mantendo a suíte de testes verde.
3. Substituir cascatas de `if/elif/else` pelo **Strategy Pattern** com polimorfismo via `abc.ABC`.
4. Validar comportamento e higiene de código com **`pytest`** e **`ruff`**.

**Critério de Sucesso:** Executar `pytest test_thundermegazord.py -v` e obter **100% de sucesso (3 passed)** após todas as refatorações.

---

## 📋 Pré-requisitos & Materiais

* Acesso ao repositório no GitHub Codespaces ou ambiente Python 3.11+ com `requirements.txt` instalado.
* Arquivos fornecidos neste laboratório:
  * [`thundermegazord.py`](thundermegazord.py): *God Class* legado com violações deliberadas de SOLID.
  * [`test_thundermegazord.py`](test_thundermegazord.py): Suíte de testes de regressão (*Golden Master* básico).

---

## 🚀 Passo a Passo Guiado

### Passo 1: Setup, Diagnóstico e Baseline Verde

1. Abra o terminal integrado (`Ctrl + ~` ou `Ctrl + J`) e navegue até a pasta do Lab 01:
   ```bash
   cd lab01-solid
   ```
2. Leia o código de [`thundermegazord.py`](thundermegazord.py) e identifique os pontos de acoplamento no método `process_central_command`.
3. Execute os testes de baseline antes de tocar no código:
   ```bash
   pytest test_thundermegazord.py -v
   ```

#### Saída Esperada no Terminal:
```text
test_thundermegazord.py::test_order_processing_success PASSED
test_thundermegazord.py::test_order_processing_fails_without_items PASSED
test_thundermegazord.py::test_vip_south_order_calculation PASSED

3 passed in 0.02s
```

*Baseline verde? Nunca refatore código legado sem uma rede de segurança de testes!*

---

### Passo 2: Aplicando o Princípio da Responsabilidade Única (SRP)

O método `process_central_command` mistura regras de negócio com chamadas simuladas de banco de dados e e-mail. Vamos extrair essas responsabilidades para classes dedicadas.

1. **Crie as classes de infraestrutura no topo de `thundermegazord.py` (acima de `ThunderMegazord`):**
   ```python
   class OrderRepository:
       """Persist processed order records."""

       def save(self, final_amount: float) -> None:
           order_id = str(uuid.uuid4())[:8]
           print(f"[LOG] Saving data to memory crystal {order_id}...")
           print(f"[STATUS] Final Energy Required: $ {final_amount:.2f}")


   class NotificationService:
       """Dispatch order telemetry notifications."""

       def notify(self, email: str | None) -> None:
           if email:
               print(f"[SIGNAL] Sending telemetry to {email}...")
   ```

2. **Substitua os passos 4 e 5 dentro de `process_central_command`:**
   ```python
   OrderRepository().save(final_amount)
   NotificationService().notify(order_data.get("email"))
   ```

> [!NOTE]
> Preserve exatamente a string `[STATUS] Final Energy Required: $ {final_amount:.2f}` em `OrderRepository.save`, pois o teste `test_vip_south_order_calculation` valida esse valor no `stdout`.

3. Rode `pytest test_thundermegazord.py -v` e confirme que os **3 testes** continuam verdes.

---

### Passo 3: Aplicando o Princípio Aberto-Fechado (OCP) — Descontos

Vamos eliminar o bloco `if/elif/else` de descontos usando **Strategy Pattern**.

1. **Adicione a abstração e estratégias concretas em `thundermegazord.py`:**
   ```python
   from abc import ABC, abstractmethod


   class DiscountStrategy(ABC):
       """Contract for customer tier discount calculation."""

       @abstractmethod
       def calculate(self, amount: float) -> float:
           pass


   class VIPDiscount(DiscountStrategy):
       def calculate(self, amount: float) -> float:
           return amount * 0.85


   class PremiumDiscount(DiscountStrategy):
       def calculate(self, amount: float) -> float:
           return amount * 0.90


   class StandardDiscount(DiscountStrategy):
       def calculate(self, amount: float) -> float:
           return amount * 0.95
   ```

2. **Substitua os condicionais de `customer_type` dentro de `process_central_command`:**
   ```python
   discount_strategies: dict[str, DiscountStrategy] = {
       "vip": VIPDiscount(),
       "premium": PremiumDiscount(),
       "standard": StandardDiscount(),
   }
   discount_strategy = discount_strategies.get(customer_type, StandardDiscount())
   total_amount = discount_strategy.calculate(total_amount)
   ```

3. Execute `pytest test_thundermegazord.py -v` novamente para confirmar que o comportamento permanece íntegro.

---

### Passo 4: Aplicando o Princípio Aberto-Fechado (OCP) — Fretes

Repita o **Strategy Pattern** para isolar as regras regionais de frete.

1. **Adicione a abstração e estratégias de frete em `thundermegazord.py`:**
   ```python
   class ShippingStrategy(ABC):
       """Contract for regional shipping calculation."""

       @abstractmethod
       def calculate(self) -> float:
           pass


   class NorthShipping(ShippingStrategy):
       def calculate(self) -> float:
           return 50.0


   class NortheastShipping(ShippingStrategy):
       def calculate(self) -> float:
           return 40.0


   class SouthShipping(ShippingStrategy):
       def calculate(self) -> float:
           return 30.0


   class DefaultShipping(ShippingStrategy):
       def calculate(self) -> float:
           return 20.0
   ```

2. **Substitua os condicionais de `region` em `process_central_command`:**
   ```python
   shipping_strategies: dict[str, ShippingStrategy] = {
       "north": NorthShipping(),
       "northeast": NortheastShipping(),
       "south": SouthShipping(),
   }
   shipping_strategy = shipping_strategies.get(region, DefaultShipping())
   shipping = shipping_strategy.calculate()
   ```

---

### Passo 5: Validação Final & Desafio Complementar (DIP)

1. Execute a suíte de testes e o linter:
   ```bash
   pytest test_thundermegazord.py -v
   ruff check .
   ```

#### Saída Esperada no Terminal:
```text
3 passed in 0.02s
All checks passed!
```

2. **Desafio Bônus (DIP — Inversão de Dependência):** Observe que `ThunderMegazord` ainda instancia `OrderRepository()` e `NotificationService()` diretamente dentro de `process_central_command`. Refatore o `__init__` de `ThunderMegazord` para receber essas dependências via **Injeção de Dependências** com valores padrão seguros (`repository: OrderRepository | None = None`, `notifier: NotificationService | None = None`), permitindo substituir o repositório real por um *Fake/Mock* em testes unitários sem alterar o código de negócio.
