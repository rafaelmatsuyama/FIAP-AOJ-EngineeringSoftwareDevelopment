# Lab 02 - Behavior-Driven Development (BDD) & Especificações Executáveis

**Curso / Disciplina:** MBA em Engenharia de Software (AOJ) — Engineering Software Development (ESD)  
**Ambiente:** GitHub Codespaces (Linux DevContainer) ou Local (Python 3.11+)  
**Linguagem / Stack:** Python 3.11+ / `pytest-bdd` / Gherkin / `ruff`  
**Duração Estimada:** 30 minutos

---

## 🎯 Objetivo do Lab

No Lab 01, você aplicou SOLID e desmontou o *ThunderMegazord* em estratégias modulares (`EnergyCalculator`). Agora, Product Owners e Analistas de Negócio precisam validar os critérios de aceite do sistema sem ler código Python diretamente.

Sua missão é construir **Especificações Executáveis** com **BDD (`pytest-bdd`)**, conectando cenários em Gherkin (`Given / When / Then`) ao núcleo de cálculo em [`src/calculators.py`](src/calculators.py).

Ao final deste laboratório, você será capaz de:
1. Ler e escrever especificações de negócio em **Gherkin** (`.feature`).
2. Implementar *step definitions* com `@given`, `@when`, `@then` e `parsers.parse`.
3. Vivenciar o ciclo **Red -> Green** de BDD ao adicionar uma nova regra de negócio solicitada pelo P.O.

**Critério de Sucesso:** Executar `pytest -v` e obter **100% dos cenários Gherkin verdes (`PASSED`)**, incluindo o novo cenário do Passo 4.

---

## 📋 Pré-requisitos & Materiais

* Acesso ao repositório no GitHub Codespaces ou ambiente Python 3.11+ com `requirements.txt` instalado.
* Arquivos fornecidos neste laboratório:
  * [`features/megazord.feature`](features/megazord.feature): Especificação Gherkin dos critérios de aceite.
  * [`src/calculators.py`](src/calculators.py): Núcleo de estratégias de desconto e frete (`EnergyCalculator`).
  * [`tests/test_megazord_steps.py`](tests/test_megazord_steps.py): Arquivo de *steps* inicial com `NotImplementedError` intencional.

---

## 🚀 Passo a Passo Guiado

### Passo 1: Setup e Baseline Vermelho (*Red*)

1. Abra o terminal integrado e navegue para a pasta do Lab 02:
   ```bash
   cd lab02-bdd
   ```
2. Execute a suíte de testes inicial:
   ```bash
   pytest -v
   ```

#### Saída Esperada no Terminal:
```text
FAILED tests/test_megazord_steps.py::test_vip_customer_from_the_south_region_requests_heavy_equipment
NotImplementedError: Step not implemented! Follow the guide (Step 3).
1 failed in 0.05s
```

*Falhou com `NotImplementedError`? Ótimo — isso evita falsos-positivos enquanto os steps ainda não existem.*

---

### Passo 2: Entendendo o Contrato Gherkin

1. Abra [`features/megazord.feature`](features/megazord.feature) e analise as cláusulas `Given`, `And`, `When` e `Then`.
2. Observe os parâmetros entre aspas (`"vip"`, `"south"`) e numéricos (`100`, `115`). Eles serão capturados automaticamente pelo `parsers.parse`.

---

### Passo 3: Implementando os Steps em `tests/test_megazord_steps.py`

1. Abra [`tests/test_megazord_steps.py`](tests/test_megazord_steps.py), descomente `from src.calculators import EnergyCalculator` e substitua os `raise NotImplementedError(...)`:

```python
from typing import Any

from pytest_bdd import given, parsers, scenarios, then, when

from src.calculators import EnergyCalculator

scenarios("../features/megazord.feature")


@given(
    parsers.parse('the customer is of type "{customer_type}"'),
    target_fixture="context",
)
def setup_customer(customer_type: str) -> dict[str, Any]:
    return {"customer_type": customer_type}


@given(parsers.parse('the mission is in the "{region}" region'))
def setup_region(context: dict[str, Any], region: str) -> None:
    context["region"] = region


@when(
    parsers.parse(
        "the Megazord calculates the cost of a mission worth {base_amount:d}",
    ),
)
def action_calculate(context: dict[str, Any], base_amount: int) -> None:
    calculator = EnergyCalculator()
    context["final_cost"] = calculator.calculate_total(
        base_amount,
        context["customer_type"],
        context["region"],
    )


@then(parsers.parse("the final energy cost should be {expected_amount:d}"))
def check_result(context: dict[str, Any], expected_amount: int) -> None:
    assert context["final_cost"] == expected_amount
```

2. Execute novamente `pytest -v`:
```text
test_vip_customer_from_the_south_region_requests_heavy_equipment PASSED
1 passed in 0.04s
```

---

### Passo 4: Desafio Prático — Nova Regra do P.O. (*Red -> Green*)

O Product Owner acabou de definir uma nova regra de negócio:
> *"Se o cliente for do tipo **`delinquent`** (inadimplente), ele **não recebe desconto** (paga 100% do valor base). Além disso, se estiver na região **`north`**, o frete custa o dobro da tabela normal (**100.0** em vez de 50.0)."*

Execute o ciclo completo de BDD:
1. **Red:** Adicione o novo `Scenario` em [`features/megazord.feature`](features/megazord.feature) para um cliente `"delinquent"` na região `"north"` com missão de valor `100` (custo final esperado: `200`).
2. Rode `pytest -v` e confirme que o novo cenário falha (`115 != 200`, pois `StandardDiscount` + `NorthShipping` ainda estão sendo aplicados).
3. **Green:** Crie `DelinquentDiscount` e `DelinquentNorthShipping` em [`src/calculators.py`](src/calculators.py) e atualize `EnergyCalculator` para aplicar a regra composta.
4. Rode `pytest -v` e `ruff check .` e confirme **2 passed** e **All checks passed!**.
