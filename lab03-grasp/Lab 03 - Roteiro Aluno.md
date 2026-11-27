# Lab 03 - Princípios GRASP: Information Expert & Creator (A Taverna Anêmica)

**Curso / Disciplina:** MBA em Engenharia de Software (AOJ) — Engineering Software Development (ESD)  
**Ambiente:** GitHub Codespaces (Linux DevContainer) ou Local (Python 3.11+)  
**Linguagem / Stack:** Python 3.11+ / `pytest` / `ruff` / GRASP  
**Duração Estimada:** 30 minutos

---

## 🎯 Objetivo do Lab

Neste laboratório, você assumirá o papel de Engenheiro(a) de Software encarregado(a) de evoluir o módulo de uma Taverna de RPG em [`tavern.py`](tavern.py). Atualmente, o sistema sofre do anti-padrão **Modelo de Domínio Anêmico**:

* As classes de domínio (`InventoryItem` e `Inventory`) funcionam apenas como "sacos de dados" sem comportamento próprio.
* Toda a lógica de criação e cálculo está concentrada em `TavernkeeperService`, que invade a estrutura interna de `Inventory` para somar preços e instanciar itens.

Ao final deste laboratório, você será capaz de:
1. Diagnosticar o anti-padrão **Modelo de Domínio Anêmico** em código orientado a objetos.
2. Aplicar **Information Expert** (Especialista da Informação) movendo cálculos para a classe detentora dos dados.
3. Aplicar **Creator** (Criador) delegando a instanciação de `InventoryItem` para `Inventory`.
4. Implementar uma regra tributária isolada no domínio e validar com **`pytest`** e **`ruff`**.

**Critério de Sucesso:** Executar `pytest test_tavern.py -v` e obter **100% de sucesso (2 passed)** após concluir a refatoração e o desafio final.

---

## 📋 Pré-requisitos & Materiais

* Acesso ao repositório no GitHub Codespaces ou ambiente Python 3.11+ com `requirements.txt` instalado.
* Arquivos fornecidos neste laboratório:
  * [`tavern.py`](tavern.py): Domínio anêmico legado com violações intencionais de GRASP.
  * [`test_tavern.py`](test_tavern.py): Suíte de testes com cenário base verde e desafio final em estado *Red*.

---

## 🚀 Passo a Passo Guiado

### Passo 1: Setup, Diagnóstico e Baseline (*Red-Green*)

1. Abra o terminal integrado (`Ctrl + ~` ou `Ctrl + J`) e navegue até a pasta do Lab 03:
   ```bash
   cd lab03-grasp
   ```
2. Leia [`tavern.py`](tavern.py) e observe os dois problemas estruturais:
   * `Inventory` armazena `self.items`, mas não possui nenhum método de negócio.
   * `TavernkeeperService` instancia `InventoryItem` diretamente e percorre `inventory.items` para somar preços.
3. Execute os testes iniciais antes de alterar o código:
   ```bash
   pytest test_tavern.py -v
   ```

#### Saída Esperada no Terminal:
```text
test_tavern.py::test_basic_item_sale PASSED
test_tavern.py::test_magic_tax_final_challenge FAILED

1 failed, 1 passed in 0.03s
```

*`test_basic_item_sale` está verde e `test_magic_tax_final_challenge` está vermelho (esperado). Essa é a nossa rede de segurança para refatorar.*

---

### Passo 2: Aplicando *Information Expert* (O Especialista)

O princípio **Information Expert** determina que a responsabilidade de executar um cálculo deve pertencer à classe que possui as informações necessárias para realizá-lo. Como `Inventory` detém a lista `self.items`, ela é a especialista para calcular o valor total.

1. **Adicione o método `calculate_total_value` na classe `Inventory` em `tavern.py`:**
   ```python
   class Inventory:
       """Domain container managing inventory items and valuation."""

       def __init__(self) -> None:
           self.items: list[InventoryItem] = []

       def calculate_total_value(self) -> float:
           """Return the sum of all item prices in the inventory."""
           return sum(item.price for item in self.items)
   ```

2. **Delegue o cálculo em `TavernkeeperService.calculate_backpack_total`:**
   ```python
   def calculate_backpack_total(self, inventory: Inventory) -> float:
       """Delegate total calculation to the Inventory expert."""
       return inventory.calculate_total_value()
   ```

3. Execute `pytest test_tavern.py -v` e confirme que `test_basic_item_sale` continua verde.

---

### Passo 3: Aplicando *Creator* (O Criador)

O princípio **Creator** estabelece que, se uma classe `B` agrega ou contém instâncias de `A`, então `B` deve ser responsável por instanciar `A`. `Inventory` guarda `InventoryItem`; portanto, `TavernkeeperService` não deve acoplar-se diretamente ao construtor de `InventoryItem`.

1. **Adicione `add_new_item` na classe `Inventory` em `tavern.py`:**
   ```python
   def add_new_item(self, name: str, price: float) -> InventoryItem:
       """Create and store a new item inside the inventory."""
       new_item = InventoryItem(name, price)
       self.items.append(new_item)
       return new_item
   ```

2. **Simplifique `sell_potion` e `sell_sword` em `TavernkeeperService`:**
   ```python
   def sell_potion(self, inventory: Inventory) -> None:
       """Sell a healing potion using Inventory as Creator."""
       print("Tavernkeeper: 'Here is your potion, traveler!'")
       inventory.add_new_item("Potion of Healing", 50.0)

   def sell_sword(self, inventory: Inventory) -> None:
       """Sell a longsword using Inventory as Creator."""
       print("Tavernkeeper: 'This is a razor-sharp blade!'")
       inventory.add_new_item("Longsword", 150.0)
   ```

3. Execute `pytest test_tavern.py -v` novamente e confirme que `test_basic_item_sale` segue passando.

---

### Passo 4: Desafio Prático (A Taxa Mágica) & Validação Final

O Rei instituiu um novo imposto da Guilda na Taverna:

> **Regra de Negócio:** Todo item mágico comprado deve pagar **10% de taxa adicional** no cálculo do valor total (`item.price * 1.10`). Consideram-se itens mágicos todos aqueles cujo nome começa com `"Potion"` (ex: `"Potion of Healing"`).

1. **Atualize `Inventory.calculate_total_value` em `tavern.py`:**
   * Incorpore a regra da Taxa Mágica diretamente no domínio (`Inventory`) sem alterar uma única linha de `TavernkeeperService`.
   * Dica: evite números mágicos soltos definindo constantes ou explicando o fator `1.10`.
2. **Execute a validação completa de testes e linter:**
   ```bash
   pytest test_tavern.py -v
   ruff check .
   ```

#### Saída Esperada no Terminal:
```text
test_tavern.py::test_basic_item_sale PASSED
test_tavern.py::test_magic_tax_final_challenge PASSED

2 passed in 0.03s
All checks passed!
```

3. **Desafio Reflexivo (Arquitetura):** Note que ao colocar `if item.name.startswith("Potion")` dentro de `Inventory.calculate_total_value`, criamos uma regra condicional fixa. Como você evoluiria esse cálculo usando **GRASP Polymorphism** ou o **Strategy Pattern** (visto no Lab 01) para suportar novas categorias de imposto (ex: armas raras, pergaminhos) sem alterar `Inventory`?
