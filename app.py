from flask import Flask, render_template, request, jsonify, session
from flask_cors import CORS
import sqlite3
from functools import wraps
import hashlib
import secrets
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', secrets.token_hex(32))
CORS(app)

# Database connection
def get_db_connection():
    conn = sqlite3.connect('ecommerce.db')
    conn.row_factory = sqlite3.Row
    return conn

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Create users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            name TEXT NOT NULL,
            role TEXT DEFAULT 'user',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Create products table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            slug TEXT UNIQUE NOT NULL,
            description TEXT,
            price REAL NOT NULL,
            stock INTEGER NOT NULL DEFAULT 0,
            image_url TEXT,
            category TEXT,
            brand TEXT,
            rating REAL DEFAULT 4.5,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Create orders table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            total_amount REAL NOT NULL,
            status TEXT DEFAULT 'pending',
            shipping_address TEXT NOT NULL,
            payment_method TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    ''')
    
    # Create order_items table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS order_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL,
            price REAL NOT NULL,
            FOREIGN KEY (order_id) REFERENCES orders (id),
            FOREIGN KEY (product_id) REFERENCES products (id)
        )
    ''')
    
    # Insert ALL products with CORRECT images based on names
    cursor.execute("SELECT COUNT(*) FROM products")
    if cursor.fetchone()[0] == 0:
        products = [
            # Laptops
            ('macbook-pro-m3', 'MacBook Pro M3', 'Apple MacBook Pro with M3 chip, 16GB RAM, 512GB SSD, 14-inch Liquid Retina XDR display', 1999.99, 15, 'https://images.unsplash.com/photo-1517336714731-489689fd1ca8?w=500', 'Laptops', 'Apple', 4.9),
            ('dell-xps-15', 'Dell XPS 15', 'Dell XPS 15 with Intel Core i9, 32GB RAM, 1TB SSD, OLED 4K display', 1899.99, 10, 'https://images.unsplash.com/photo-1593642632823-8f785ba67e45?w=500', 'Laptops', 'Dell', 4.8),
            ('hp-spectre', 'HP Spectre x360', 'HP Spectre x360 2-in-1 laptop, Intel Core i7, 16GB RAM, 512GB SSD', 1399.99, 12, 'https://images.unsplash.com/photo-1588872657578-7efd1f1555ed?w=500', 'Laptops', 'HP', 4.7),
            ('lenovo-thinkpad', 'Lenovo ThinkPad X1', 'Lenovo ThinkPad X1 Carbon, Intel Core i7, 16GB RAM, 512GB SSD', 1499.99, 8, 'https://images.unsplash.com/photo-1588872657578-7efd1f1555ed?w=500', 'Laptops', 'Lenovo', 4.8),
            ('asus-rog', 'Asus ROG Zephyrus', 'Asus ROG Zephyrus Gaming Laptop, Ryzen 9, RTX 4070, 32GB RAM', 2299.99, 5, 'https://images.unsplash.com/photo-1603302576837-37561b2e2302?w=500', 'Laptops', 'Asus', 4.9),
            
            # Smartphones
            ('iphone-15-pro', 'iPhone 15 Pro Max', 'Apple iPhone 15 Pro Max, 256GB, Titanium, A17 Pro chip, USB-C', 1199.99, 25, 'https://images.unsplash.com/photo-1696446701796-612f10ff6d4b?w=500', 'Smartphones', 'Apple', 4.9),
            ('samsung-s24-ultra', 'Samsung Galaxy S24 Ultra', 'Samsung Galaxy S24 Ultra, 256GB, 200MP camera, S Pen included', 1099.99, 20, 'https://images.unsplash.com/photo-1610945265064-0e34e5519bbf?w=500', 'Smartphones', 'Samsung', 4.8),
            ('google-pixel-8', 'Google Pixel 8 Pro', 'Google Pixel 8 Pro, 128GB, Best camera AI, 7 years of updates', 899.99, 18, 'https://images.unsplash.com/photo-1598327105666-5b89351aff97?w=500', 'Smartphones', 'Google', 4.7),
            ('oneplus-12', 'OnePlus 12', 'OnePlus 12, 16GB RAM, 256GB, 50MP camera, 100W charging', 799.99, 30, 'https://images.unsplash.com/photo-1616348436168-de43ad0db179?w=500', 'Smartphones', 'OnePlus', 4.6),
            ('xiaomi-14-pro', 'Xiaomi 14 Pro', 'Xiaomi 14 Pro, Snapdragon 8 Gen 3, 12GB RAM, 256GB', 699.99, 22, 'https://images.unsplash.com/photo-1676066215018-35fd2b622f5a?w=500', 'Smartphones', 'Xiaomi', 4.5),
            
            # Headphones
            ('sony-wh1000xm5', 'Sony WH-1000XM5', 'Sony WH-1000XM5 Wireless Noise Cancelling Headphones, 30hr battery', 399.99, 35, 'https://images.unsplash.com/photo-1618366712010-f4ae9c647dcb?w=500', 'Audio', 'Sony', 4.9),
            ('airpods-pro-2', 'AirPods Pro 2', 'Apple AirPods Pro 2 with USB-C, Active Noise Cancellation', 249.99, 50, 'https://images.unsplash.com/photo-1600294037681-c80b4c3f1d2b?w=500', 'Audio', 'Apple', 4.8),
            ('bose-qc45', 'Bose QuietComfort 45', 'Bose QuietComfort 45 Wireless Headphones, Quiet and Comfortable', 329.99, 28, 'https://images.unsplash.com/photo-1590658268037-6bf12165a8df?w=500', 'Audio', 'Bose', 4.7),
            ('jbl-flip-6', 'JBL Flip 6', 'JBL Flip 6 Portable Bluetooth Speaker, Waterproof, 12hr playtime', 129.99, 45, 'https://images.unsplash.com/photo-1608043152269-423dbba4e7e1?w=500', 'Audio', 'JBL', 4.6),
            
            # Smartwatches
            ('apple-watch-ultra', 'Apple Watch Ultra 2', 'Apple Watch Ultra 2, 49mm Titanium, GPS + Cellular, 100m water resistant', 799.99, 20, 'https://images.unsplash.com/photo-1546868871-7041f2a55e12?w=500', 'Wearables', 'Apple', 4.9),
            ('galaxy-watch-6', 'Samsung Galaxy Watch 6', 'Samsung Galaxy Watch 6 Classic, 47mm, Rotating Bezel', 399.99, 30, 'https://images.unsplash.com/photo-1579586337278-3befd40fd17a?w=500', 'Wearables', 'Samsung', 4.7),
            ('garmin-fenix-7', 'Garmin Fenix 7', 'Garmin Fenix 7 Sapphire Solar, GPS Smartwatch, Multisport', 699.99, 15, 'https://images.unsplash.com/photo-1575311373937-040b8e1fd5b6?w=500', 'Wearables', 'Garmin', 4.8),
            
            # Gaming
            ('logitech-g-pro', 'Logitech G Pro X', 'Logitech G Pro X Superlight Wireless Gaming Mouse, 63g', 149.99, 45, 'https://images.unsplash.com/photo-1615663245857-ac93bb7c39e7?w=500', 'Gaming', 'Logitech', 4.9),
            ('razer-blackwidow', 'Razer BlackWidow V4', 'Razer BlackWidow V4 Pro Mechanical Gaming Keyboard', 179.99, 35, 'https://images.unsplash.com/photo-1587829741301-dc798b83add3?w=500', 'Gaming', 'Razer', 4.8),
            ('steelseries-arctis', 'SteelSeries Arctis Pro', 'SteelSeries Arctis Nova Pro Wireless Gaming Headset', 349.99, 25, 'https://images.unsplash.com/photo-1599661046289-e31897846e41?w=500', 'Gaming', 'SteelSeries', 4.7),
            ('corsair-k100', 'Corsair K100 RGB', 'Corsair K100 RGB Optical-Mechanical Gaming Keyboard', 229.99, 20, 'https://images.unsplash.com/photo-1587829741301-dc798b83add3?w=500', 'Gaming', 'Corsair', 4.8),
            
            # Accessories
            ('anker-powerbank', 'Anker Power Bank', 'Anker 20,000mAh Power Bank, Fast Charging, USB-C', 49.99, 100, 'https://images.unsplash.com/photo-1609599006353-e629aa8fe9a7?w=500', 'Accessories', 'Anker', 4.7),
            ('magsafe-charger', 'Apple MagSafe Charger', 'Apple MagSafe Wireless Charger, 15W fast charging', 39.99, 80, 'https://images.unsplash.com/photo-1633114128174-2f8aa49759b0?w=500', 'Accessories', 'Apple', 4.6),
            ('samsung-ssd', 'Samsung EVO SSD', 'Samsung EVO 1TB External SSD, Up to 1050MB/s', 119.99, 60, 'https://images.unsplash.com/photo-1587202372775-e229f172b9d7?w=500', 'Accessories', 'Samsung', 4.8),
            ('mx-master-3s', 'Logitech MX Master 3S', 'Logitech MX Master 3S Wireless Mouse, 8K DPI, Silent Clicks', 99.99, 55, 'https://images.unsplash.com/photo-1615663245857-ac93bb7c39e7?w=500', 'Accessories', 'Logitech', 4.9),
            
            # Monitors & Electronics
            ('4k-monitor', '4K Monitor', '27-inch 4K UHD Display, HDR10, 99% sRGB, USB-C', 499.99, 12, 'https://images.unsplash.com/photo-1527443224154-c4a3942d3acf?w=500', 'Electronics', 'LG', 4.7),
            ('wireless-earbuds', 'Wireless Earbuds', 'True Wireless Earbuds with Charging Case, 24hr Battery', 149.99, 60, 'https://images.unsplash.com/photo-1590658268037-6bf12165a8df?w=500', 'Audio', 'SoundCore', 4.5),
            ('sony-camera', 'Sony A7 IV Camera', 'Sony Alpha 7 IV Full-frame Mirrorless Camera, 33MP', 2499.99, 8, 'https://images.unsplash.com/photo-1516035069371-29a1b244cc32?w=500', 'Cameras', 'Sony', 4.9),
            ('dji-drone', 'DJI Mini 4 Pro', 'DJI Mini 4 Pro Drone with Camera, 4K HDR Video, 34min flight', 759.99, 12, 'https://images.unsplash.com/photo-1507582020474-9a35b7d455d9?w=500', 'Electronics', 'DJI', 4.8),
            ('gopro-hero', 'GoPro Hero 12', 'GoPro HERO12 Black, Waterproof Action Camera, 5.3K Video', 399.99, 25, 'https://images.unsplash.com/photo-1526170375885-4d8ecf77b99f?w=500', 'Cameras', 'GoPro', 4.7)
        ]
        
        cursor.executemany("""
            INSERT INTO products (slug, name, description, price, stock, image_url, category, brand, rating) 
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, products)
    
    # Create admin user
    cursor.execute("SELECT COUNT(*) FROM users WHERE email = 'admin@example.com'")
    if cursor.fetchone()[0] == 0:
        cursor.execute("INSERT INTO users (email, password, name, role) VALUES (?, ?, ?, ?)",
                      ('admin@example.com', hash_password('admin123'), 'Admin User', 'admin'))
    
    # Create demo user
    cursor.execute("SELECT COUNT(*) FROM users WHERE email = 'user@example.com'")
    if cursor.fetchone()[0] == 0:
        cursor.execute("INSERT INTO users (email, password, name, role) VALUES (?, ?, ?, ?)",
                      ('user@example.com', hash_password('user123'), 'Demo User', 'user'))
    
    conn.commit()
    conn.close()
    print("✅ Database initialized with 30+ products with correct images!")

# Decorators
def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            return jsonify({'error': 'Please login first'}), 401
        return f(*args, **kwargs)
    return decorated

def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session or session.get('role') != 'admin':
            return jsonify({'error': 'Admin access required'}), 403
        return f(*args, **kwargs)
    return decorated

# Page Routes
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/product/<slug>')
def product_detail(slug):
    return render_template('product_detail.html', slug=slug)

@app.route('/login')
def login_page():
    return render_template('login.html')

@app.route('/register')
def register_page():
    return render_template('register.html')

@app.route('/cart')
def cart_page():
    return render_template('cart.html')

@app.route('/checkout')
def checkout_page():
    return render_template('checkout.html')

@app.route('/orders')
def orders_page():
    return render_template('orders.html')

@app.route('/admin')
def admin_dashboard():
    return render_template('admin/dashboard.html')

@app.route('/admin/products')
def admin_products():
    return render_template('admin/products.html')

# API Routes
@app.route('/api/check-auth', methods=['GET'])
def check_auth():
    if 'user_id' in session:
        return jsonify({
            'logged_in': True, 
            'user': {
                'id': session['user_id'], 
                'name': session.get('user_name'), 
                'email': session.get('user_email'),
                'role': session.get('role')
            }
        })
    return jsonify({'logged_in': False})

@app.route('/api/register', methods=['POST'])
def register():
    try:
        data = request.json
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO users (email, password, name, role) VALUES (?, ?, ?, ?)",
            (data['email'], hash_password(data['password']), data['name'], 'user')
        )
        conn.commit()
        conn.close()
        return jsonify({'success': True, 'message': 'Registration successful!'})
    except sqlite3.IntegrityError:
        return jsonify({'success': False, 'error': 'Email already exists'}), 400
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 400

@app.route('/api/login', methods=['POST'])
def login():
    try:
        data = request.json
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, name, email, role FROM users WHERE email = ? AND password = ?",
            (data['email'], hash_password(data['password']))
        )
        user = cursor.fetchone()
        conn.close()
        
        if user:
            session['user_id'] = user[0]
            session['user_name'] = user[1]
            session['user_email'] = user[2]
            session['role'] = user[3]
            return jsonify({'success': True, 'user': {'id': user[0], 'name': user[1], 'email': user[2], 'role': user[3]}})
        return jsonify({'success': False, 'error': 'Invalid credentials'}), 401
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 400

@app.route('/api/logout', methods=['POST'])
def logout():
    session.clear()
    return jsonify({'success': True})

@app.route('/api/products', methods=['GET'])
def get_products():
    conn = get_db_connection()
    products = conn.execute("SELECT * FROM products WHERE stock > 0 ORDER BY id DESC").fetchall()
    conn.close()
    return jsonify([dict(p) for p in products])

@app.route('/api/products/<slug>', methods=['GET'])
def get_product(slug):
    conn = get_db_connection()
    product = conn.execute("SELECT * FROM products WHERE slug = ?", (slug,)).fetchone()
    conn.close()
    if product:
        return jsonify(dict(product))
    return jsonify({'error': 'Product not found'}), 404

@app.route('/api/orders', methods=['POST'])
@login_required
def create_order():
    try:
        data = request.json
        cart_items = data.get('cart_items', [])
        shipping_address = data.get('shipping_address')
        payment_method = data.get('payment_method')
        
        if not cart_items:
            return jsonify({'error': 'Cart is empty'}), 400
        
        total_amount = sum(float(item['price']) * int(item['quantity']) for item in cart_items)
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute(
            "INSERT INTO orders (user_id, total_amount, shipping_address, payment_method) VALUES (?, ?, ?, ?)",
            (session['user_id'], total_amount, shipping_address, payment_method)
        )
        order_id = cursor.lastrowid
        
        for item in cart_items:
            cursor.execute(
                "INSERT INTO order_items (order_id, product_id, quantity, price) VALUES (?, ?, ?, ?)",
                (order_id, item['product_id'], item['quantity'], item['price'])
            )
            cursor.execute(
                "UPDATE products SET stock = stock - ? WHERE id = ?",
                (item['quantity'], item['product_id'])
            )
        
        conn.commit()
        conn.close()
        
        return jsonify({'success': True, 'order_id': order_id})
    except Exception as e:
        return jsonify({'error': str(e)}), 400

@app.route('/api/orders', methods=['GET'])
@login_required
def get_orders():
    conn = get_db_connection()
    cursor = conn.cursor()
    orders = cursor.execute(
        "SELECT * FROM orders WHERE user_id = ? ORDER BY created_at DESC",
        (session['user_id'],)
    ).fetchall()
    
    result = []
    for order in orders:
        o = dict(order)
        items = cursor.execute(
            """SELECT oi.*, p.name, p.image_url 
               FROM order_items oi 
               JOIN products p ON oi.product_id = p.id 
               WHERE oi.order_id = ?""",
            (o['id'],)
        ).fetchall()
        o['items'] = [dict(i) for i in items]
        result.append(o)
    
    conn.close()
    return jsonify(result)

@app.route('/api/admin/stats', methods=['GET'])
@admin_required
def admin_stats():
    conn = get_db_connection()
    stats = {
        'total_products': conn.execute("SELECT COUNT(*) FROM products").fetchone()[0],
        'total_orders': conn.execute("SELECT COUNT(*) FROM orders").fetchone()[0],
        'total_users': conn.execute("SELECT COUNT(*) FROM users WHERE role='user'").fetchone()[0],
        'total_revenue': conn.execute("SELECT COALESCE(SUM(total_amount),0) FROM orders").fetchone()[0]
    }
    conn.close()
    return jsonify(stats)

if __name__ == '__main__':
    init_db()
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=True)