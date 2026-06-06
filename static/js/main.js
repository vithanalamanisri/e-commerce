// Global variables
let currentUser = null;

// Initialize on page load
document.addEventListener('DOMContentLoaded', () => {
    checkAuthStatus();
    updateCartCount();
});

// Check authentication status
async function checkAuthStatus() {
    try {
        const response = await fetch('/api/check-auth');
        const data = await response.json();
        if (data.logged_in) {
            currentUser = data.user;
            updateUIForLoggedInUser();
        }
    } catch (error) {
        console.error('Auth check failed:', error);
    }
}

// Update UI for logged in user
function updateUIForLoggedInUser() {
    const authButtons = document.querySelector('.auth-buttons');
    if (authButtons) {
        authButtons.innerHTML = `
            <div class="dropdown">
                <button class="btn btn-outline-primary dropdown-toggle" type="button" data-bs-toggle="dropdown">
                    👤 ${currentUser.name}
                </button>
                <ul class="dropdown-menu">
                    <li><a class="dropdown-item" href="/orders">📦 My Orders</a></li>
                    <li><hr class="dropdown-divider"></li>
                    <li><a class="dropdown-item" href="#" onclick="logout()">🚪 Logout</a></li>
                </ul>
            </div>
        `;
    }
}

// Update cart count in navbar
function updateCartCount() {
    const cart = JSON.parse(localStorage.getItem('cart') || '[]');
    const count = cart.reduce((sum, item) => sum + item.quantity, 0);
    const cartBadge = document.getElementById('cart-count');
    if (cartBadge) {
        cartBadge.textContent = count;
        cartBadge.style.display = count > 0 ? 'inline-block' : 'none';
    }
}

// Add to cart function
function addToCart(productId, name, price, imageUrl) {
    let cart = JSON.parse(localStorage.getItem('cart') || '[]');
    const existingItem = cart.find(item => item.product_id === productId);
    
    if (existingItem) {
        existingItem.quantity++;
    } else {
        cart.push({
            product_id: productId,
            name: name,
            price: price,
            quantity: 1,
            image_url: imageUrl
        });
    }
    
    localStorage.setItem('cart', JSON.stringify(cart));
    updateCartCount();
    showToast('Product added to cart!', 'success');
}

// Show toast notification
function showToast(message, type = 'success') {
    const toast = document.createElement('div');
    toast.className = `toast-notification toast-${type}`;
    toast.innerHTML = `
        <div style="display: flex; align-items: center; gap: 10px;">
            <span>${type === 'success' ? '✅' : '❌'}</span>
            <span>${message}</span>
        </div>
    `;
    document.body.appendChild(toast);
    
    setTimeout(() => {
        toast.remove();
    }, 3000);
}

// Logout function
async function logout() {
    try {
        await fetch('/api/logout', { method: 'POST' });
        localStorage.removeItem('cart');
        window.location.href = '/';
    } catch (error) {
        console.error('Logout failed:', error);
    }
}

// Format currency
function formatCurrency(amount) {
    return new Intl.NumberFormat('en-US', {
        style: 'currency',
        currency: 'USD'
    }).format(amount);
}

// Load products with pagination
let currentPage = 1;
const productsPerPage = 8;

async function loadProducts(page = 1) {
    showLoading();
    try {
        const response = await fetch('/api/products');
        const products = await response.json();
        const start = (page - 1) * productsPerPage;
        const paginatedProducts = products.slice(start, start + productsPerPage);
        
        displayProducts(paginatedProducts);
        setupPagination(products.length, page);
    } catch (error) {
        console.error('Failed to load products:', error);
        showToast('Failed to load products', 'error');
    }
    hideLoading();
}

function displayProducts(products) {
    const container = document.getElementById('products-container');
    if (!container) return;
    
    if (products.length === 0) {
        container.innerHTML = '<div class="col-12 text-center">No products available</div>';
        return;
    }
    
    container.innerHTML = products.map(product => `
        <div class="col-md-3 col-sm-6">
            <div class="product-card" onclick="viewProduct(${product.id})">
                <img src="${product.image_url || 'https://via.placeholder.com/300'}" alt="${product.name}">
                <div class="product-info">
                    <h3 class="product-title">${product.name}</h3>
                    <p class="product-price">${formatCurrency(product.price)}</p>
                    <p class="product-stock">✓ In Stock (${product.stock})</p>
                    <button class="btn-add-cart" onclick="event.stopPropagation(); addToCart(${product.id}, '${product.name}', ${product.price}, '${product.image_url}')">
                        🛒 Add to Cart
                    </button>
                </div>
            </div>
        </div>
    `).join('');
}

function viewProduct(productId) {
    window.location.href = `/product/${productId}`;
}

function showLoading() {
    const container = document.getElementById('products-container');
    if (container) {
        container.innerHTML = '<div class="col-12 text-center"><div class="spinner"></div></div>';
    }
}

function hideLoading() {
    // Loading removed when products are displayed
}

function setupPagination(totalItems, currentPage) {
    const totalPages = Math.ceil(totalItems / productsPerPage);
    const paginationContainer = document.getElementById('pagination');
    if (!paginationContainer || totalPages <= 1) return;
    
    let paginationHTML = '<nav><ul class="pagination justify-content-center">';
    
    // Previous button
    paginationHTML += `
        <li class="page-item ${currentPage === 1 ? 'disabled' : ''}">
            <a class="page-link" href="#" onclick="changePage(${currentPage - 1}); return false;">Previous</a>
        </li>
    `;
    
    // Page numbers
    for (let i = 1; i <= totalPages; i++) {
        paginationHTML += `
            <li class="page-item ${i === currentPage ? 'active' : ''}">
                <a class="page-link" href="#" onclick="changePage(${i}); return false;">${i}</a>
            </li>
        `;
    }
    
    // Next button
    paginationHTML += `
        <li class="page-item ${currentPage === totalPages ? 'disabled' : ''}">
            <a class="page-link" href="#" onclick="changePage(${currentPage + 1}); return false;">Next</a>
        </li>
    `;
    
    paginationHTML += '</ul></nav>';
    paginationContainer.innerHTML = paginationHTML;
}

function changePage(page) {
    currentPage = page;
    loadProducts(page);
    window.scrollTo({ top: 0, behavior: 'smooth' });
}

// Export functions for global use
window.addToCart = addToCart;
window.logout = logout;
window.viewProduct = viewProduct;
window.changePage = changePage;
window.loadProducts = loadProducts;