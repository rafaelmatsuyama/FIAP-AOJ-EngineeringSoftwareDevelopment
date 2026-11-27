async function renderCatalog() {
    const response = await fetch('/api/v1/catalog');
    const data = await response.json();
    const container = document.getElementById('showcase-list');
    container.innerHTML = '';

    data.products.forEach((p) => {
        const div = document.createElement('div');
        div.className = 'product';
        div.innerHTML = `<span><strong>${p.name}</strong> - $ ${p.price}</span><button onclick="addToCart('${p.name}', ${p.price})">Add</button>`;
        container.appendChild(div);
    });
}

function addToCart(name, price) {
    console.log(`[CATALOG] Event placeholder: Add ${name} ($ ${price})`);
}

renderCatalog();
