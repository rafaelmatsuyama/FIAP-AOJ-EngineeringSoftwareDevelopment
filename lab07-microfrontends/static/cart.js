const cart = { items: [], total: 0 };

function updateCartUI() {
    const list = document.getElementById('cart-list');
    const totalEl = document.getElementById('cart-total');
    list.innerHTML = cart.items.length === 0 ? 'Empty' : '';

    cart.items.forEach((item) => {
        const div = document.createElement('div');
        div.className = 'cart-item';
        div.innerText = `${item.name} - $ ${item.price.toFixed(2)}`;
        list.appendChild(div);
    });

    totalEl.innerText = cart.total.toFixed(2);
}

updateCartUI();
