# Lab 07 - Micro Frontends, `CustomEvent` Bus & BFF FastAPI

**Curso / Disciplina:** MBA em Engenharia de Software (AOJ) — Engineering Software Development (ESD)  
**Ambiente:** GitHub Codespaces (Linux DevContainer) ou Local (Python 3.11+)  
**Linguagem / Stack:** Python 3.11+ / FastAPI / `httpx2` / JavaScript (`CustomEvent`) / `pytest`  
**Duração Estimada:** 30 minutos (20 min Missão + 10 min Masterclass)

---

## 🎯 Objetivo do Lab

Neste laboratório, você resolverá o problema do **"Front-end Monolítico"** e do excesso de chamadas HTTP combinando o padrão **Micro Frontends** desacoplados via navegador com um **BFF (Backend-For-Frontend)** em FastAPI.

Atualmente, na *Frankenstein Store* ([`static/index.html`](static/index.html)):
* O fragmento de **Catálogo** ([`static/catalog.js`](static/catalog.js)) consome `/api/v1/catalog` sem visibilidade de estoque e apenas registra no console quando o usuário clica em **Add**.
* O fragmento de **Carrinho** ([`static/cart.js`](static/cart.js)) não recebe nenhuma notificação e permanece sempre vazio.

Ao final deste laboratório, você será capaz de:
1. Migrar um fragmento de front-end para consumir um endpoint **BFF** consolidado (`/api/bff/home`).
2. Desacoplar Micro Frontends no navegador utilizando um **Event Bus nativo** via `window.dispatchEvent(new CustomEvent(...))`.
3. Implementar assinantes independentes (`window.addEventListener("cart:add", ...)`) garantindo que o Carrinho evolua sem conhecer o Catálogo.
4. Validar os contratos da API e assets estáticos com **`pytest`** (`TestClient`).

**Critério de Sucesso:** Ao clicar em **Add** no navegador, o carrinho atualiza instantaneamente sem acoplamento direto entre scripts, e `pytest test_lab07.py -v` permanece **100% verde (3 passed)**.

---

## 📋 Pré-requisitos & Materiais

* Acesso ao repositório no GitHub Codespaces ou ambiente Python 3.11+ com `requirements.txt` instalado.
* Arquivos fornecidos neste laboratório:
  * [`main.py`](main.py): Servidor FastAPI com endpoints `/api/v1/catalog`, `/api/v1/inventory/{id}`, `/api/bff/home` e entrega dos arquivos estáticos.
  * [`static/index.html`](static/index.html): *Shell* HTML hospedando os dois fragmentos independentes.
  * [`static/catalog.js`](static/catalog.js) e [`static/cart.js`](static/cart.js): Micro Frontends desacoplados.
  * [`test_lab07.py`](test_lab07.py): Suíte de validação dos endpoints e assets estáticos.

---

## 🚀 Passo a Passo Guiado

### Passo 1: Setup e Diagnóstico da "Loja Frankenstein"

1. Abra o terminal integrado (`Ctrl + ~` ou `Ctrl + J`) e navegue até a pasta do Lab 07:
   ```bash
   cd lab07-microfrontends
   ```
2. Valide os contratos base da API e dos assets estáticos:
   ```bash
   pytest test_lab07.py -v
   ```
3. Inicie o servidor FastAPI para visualizar o comportamento no navegador:
   ```bash
   uvicorn main:app --reload
   ```
4. Abra `http://localhost:8000` (ou o link encaminhado do Codespaces). Clique em **Add** e observe no DevTools (`F12 > Console`) que o carrinho ainda não reage.

---

### Passo 2: Otimizando o Consumo via BFF (`static/catalog.js`)

O time de back-end já disponibilizou o agregador `GET /api/bff/home` em [`main.py`](main.py), que retorna a lista `showcase` já enriquecida com `stock`.

Atualize `renderCatalog()` em [`static/catalog.js`](static/catalog.js):

```javascript
async function renderCatalog() {
    // Switch from /api/v1/catalog to the consolidated BFF endpoint
    const response = await fetch('/api/bff/home');
    const data = await response.json();

    const container = document.getElementById('showcase-list');
    container.innerHTML = '';

    // Note: BFF returns 'showcase' instead of 'products'
    data.showcase.forEach((p) => {
        const div = document.createElement('div');
        div.className = 'product';
        div.innerHTML = `
            <span><strong>${p.name}</strong> - $ ${p.price}<br>
            <span class="stock-tag">Status: ${p.stock}</span></span>
            <button onclick="addToCart('${p.name}', ${p.price})">Add</button>
        `;
        container.appendChild(div);
    });
}
```

---

### Passo 3: Publicando Eventos no Event Bus (`static/catalog.js`)

Em vez de chamar uma função global do carrinho (o que criaria acoplamento forte), faça o Catálogo disparar um `CustomEvent` no `window`:

```javascript
function addToCart(name, price) {
    console.log(`[CATALOG] Dispatching cart:add event for: ${name}`);

    const event = new CustomEvent('cart:add', {
        detail: { name, price },
    });

    window.dispatchEvent(event);
}
```

---

### Passo 4: Assinando Eventos no Micro Frontend de Carrinho (`static/cart.js`)

Abra [`static/cart.js`](static/cart.js) e adicione o *listener* para reagir de forma independente ao evento `'cart:add'`:

```javascript
// Cart is fully independent: it only listens for 'cart:add' events
window.addEventListener('cart:add', (event) => {
    const { name, price } = event.detail;
    console.log(`[CART] Received add notification: ${name}`);

    cart.items.push({ name, price });
    cart.total += price;
    updateCartUI();
});
```

---

### Passo 5: Validação Final (Navegador & Contrato da API)

1. Recarregue a página (`F5`) e clique em **Add** nos produtos — confirme que o carrinho e o total atualizam em tempo real.
2. Execute a suíte de testes automatizados para confirmar que o backend e os assets estáticos seguem íntegros:

```bash
pytest test_lab07.py -v
```

#### Saída Esperada no Terminal:
```text
test_lab07.py::test_api_v1_exists PASSED                                 [ 33%]
test_lab07.py::test_bff_endpoint_exists PASSED                           [ 66%]
test_lab07.py::test_static_files_loading PASSED                          [100%]

3 passed in 0.25s
```

---

### 🧠 Desafio Reflexivo (Masterclass)
1. **Isolamento de Times:** Como `CustomEvent` permite que o time de Catálogo migre para React enquanto o time de Carrinho usa Vue ou Vanilla JS sem quebrar a integração?
2. **Riscos de Event Bus Global:** Em aplicações grandes com dezenas de Micro Frontends, que cuidados de versionamento de contrato (`event.detail` schema) e limpeza de *listeners* são necessários para evitar *silent failures*?
