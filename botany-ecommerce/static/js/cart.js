document.addEventListener('DOMContentLoaded', function() {
    // Cart dropdown toggle
    const cartIcon = document.getElementById('cart-icon');
    const cartDropdown = document.getElementById('cart-dropdown');
    
    if (cartIcon && cartDropdown) {
        cartIcon.addEventListener('click', function(e) {
            e.preventDefault();
            cartDropdown.classList.toggle('hidden');
            updateCartDropdown();
        });
        
        // Close cart dropdown when clicking outside
        document.addEventListener('click', function(e) {
            if (!cartDropdown.contains(e.target) && e.target !== cartIcon) {
                cartDropdown.classList.add('hidden');
            }
        });
    }
    
    // Add to cart functionality
    const addToCartForms = document.querySelectorAll('.add-to-cart-form');
    
    addToCartForms.forEach(form => {
        form.addEventListener('submit', function(e) {
            e.preventDefault();
            
            const formData = new FormData(form);
            
            fetch('/cart/add', {
                method: 'POST',
                body: formData,
                headers: {
                    'X-Requested-With': 'XMLHttpRequest'
                }
            })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    // Update cart count
                    const cartCountElem = document.getElementById('cart-count');
                    if (cartCountElem) {
                        cartCountElem.textContent = data.cart_count;
                        cartCountElem.classList.remove('hidden');
                    }
                    
                    // Show success message
                    const messageElem = document.createElement('div');
                    messageElem.className = 'fixed top-4 right-4 bg-green-500 text-white px-4 py-2 rounded shadow-lg z-50';
                    messageElem.textContent = data.message;
                    document.body.appendChild(messageElem);
                    
                    // Remove message after 3 seconds
                    setTimeout(() => {
                        messageElem.remove();
                    }, 3000);
                    
                    // Update cart dropdown if open
                    if (!cartDropdown.classList.contains('hidden')) {
                        updateCartDropdown();
                    }
                }
            })
            .catch(error => console.error('Error adding to cart:', error));
        });
    });
    
    // Function to update cart dropdown contents
    function updateCartDropdown() {
        fetch('/cart/?format=json', {
            headers: {
                'X-Requested-With': 'XMLHttpRequest'
            }
        })
        .then(response => response.json())
        .then(data => {
            const cartItemsContainer = document.getElementById('cart-items');
            const cartTotalElem = document.getElementById('cart-total');
            
            if (cartItemsContainer) {
                cartItemsContainer.innerHTML = '';
                
                if (data.items && data.items.length > 0) {
                    data.items.forEach(item => {
                        const itemElem = document.createElement('div');
                        itemElem.className = 'flex items-center justify-between py-2 border-b';
                        itemElem.innerHTML = `
                            <div class="flex items-center">
                                <img src="${item.image || '/static/images/default_plant.jpg'}" alt="${item.name}" class="w-12 h-12 object-cover mr-2">
                                <div>
                                    <h4 class="font-medium">${item.name}</h4>
                                    <p class="text-sm text-gray-600">$${item.price.toFixed(2)} × ${item.quantity}</p>
                                </div>
                            </div>
                            <button class="remove-cart-item text-red-500 hover:text-red-700" data-id="${item.id}">
                                <i class="fas fa-times"></i>
                            </button>
                        `;
                        cartItemsContainer.appendChild(itemElem);
                    });
                    
                    // Add remove item functionality
                    const removeButtons = document.querySelectorAll('.remove-cart-item');
                    removeButtons.forEach(button => {
                        button.addEventListener('click', function() {
                            const productId = button.getAttribute('data-id');
                            removeCartItem(productId);
                        });
                    });
                    
                    // Update total
                    if (cartTotalElem) {
                        cartTotalElem.textContent = `$${data.total.toFixed(2)}`;
                    }
                } else {
                    cartItemsContainer.innerHTML = '<p class="text-center py-4 text-gray-500">Your cart is empty</p>';
                    if (cartTotalElem) {
                        cartTotalElem.textContent = '$0.00';
                    }
                }
            }
        })
        .catch(error => console.error('Error updating cart:', error));
    }
    
    // Function to remove item from cart
    function removeCartItem(productId) {
        fetch(`/cart/remove/${productId}`, {
            method: 'POST',
            headers: {
                'X-Requested-With': 'XMLHttpRequest',
                'Content-Type': 'application/json'
            }
        })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                updateCartDropdown();
                
                // Update cart count
                const cartCountElem = document.getElementById('cart-count');
                if (cartCountElem) {
                    const newCount = parseInt(cartCountElem.textContent) - 1;
                    if (newCount > 0) {
                        cartCountElem.textContent = newCount;
                    } else {
                        cartCountElem.classList.add('hidden');
                    }
                }
            }
        })
        .catch(error => console.error('Error removing item:', error));
    }
});
