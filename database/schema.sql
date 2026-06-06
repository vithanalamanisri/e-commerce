-- Create database
CREATE DATABASE IF NOT EXISTS ecommerce_db;
USE ecommerce_db;

-- Users table
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    firebase_uid VARCHAR(128) UNIQUE NOT NULL,
    email VARCHAR(255) NOT NULL,
    name VARCHAR(100),
    role ENUM('user', 'admin') DEFAULT 'user',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Products table
CREATE TABLE IF NOT EXISTS products (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    price DECIMAL(10, 2) NOT NULL,
    stock INT NOT NULL DEFAULT 0,
    image_url VARCHAR(500),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Orders table
CREATE TABLE IF NOT EXISTS orders (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    total_amount DECIMAL(10, 2) NOT NULL,
    status ENUM('pending', 'paid', 'shipped', 'delivered') DEFAULT 'pending',
    shipping_address TEXT NOT NULL,
    payment_method VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- Order items table
CREATE TABLE IF NOT EXISTS order_items (
    id INT AUTO_INCREMENT PRIMARY KEY,
    order_id INT NOT NULL,
    product_id INT NOT NULL,
    quantity INT NOT NULL,
    price DECIMAL(10, 2) NOT NULL,
    FOREIGN KEY (order_id) REFERENCES orders(id) ON DELETE CASCADE,
    FOREIGN KEY (product_id) REFERENCES products(id)
);

-- Insert sample products
INSERT INTO products (name, description, price, stock, image_url) VALUES
('Ultrabook Pro X1', 'Latest 14-inch laptop with Intel Core i7, 16GB RAM, 512GB SSD', 1299.99, 15, 'https://images.unsplash.com/photo-1496181133206-80ce9b88a853?w=400'),
('Smartphone Elite', '6.7" AMOLED display, 128GB storage, 50MP camera', 899.99, 30, 'https://images.unsplash.com/photo-1511707171634-5f897ff02aa9?w=400'),
('Wireless Headphones', 'Noise-cancelling, 30hr battery life, premium sound', 249.99, 45, 'https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=400'),
('Smart Watch Ultra', 'Fitness tracking, GPS, heart rate monitor, 7-day battery', 399.99, 20, 'https://images.unsplash.com/photo-1523275335684-37898b6baf30?w=400'),
('Gaming Mouse', 'RGB lighting, 16000 DPI, 8 programmable buttons', 79.99, 50, 'https://images.unsplash.com/photo-1615663245857-ac93bb7c39e7?w=400'),
('Mechanical Keyboard', 'RGB backlit, mechanical switches, durable build', 159.99, 35, 'https://images.unsplash.com/photo-1587829741301-dc798b83add3?w=400');