import os, uuid
from flask import current_app as app, request, jsonify, render_template, redirect, url_for, flash
from werkzeug.security import generate_password_hash, check_password_hash
from . import db, login_manager
from .models import User, Product, ProductImage, Order, OrderItem, Payment
from flask_login import login_user, logout_user, login_required, current_user

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# --- Public pages ---
@app.route('/')
def index():
    products = Product.query.order_by(Product.created_at.desc()).limit(12).all()
    return render_template('index.html', products=products)

@app.route('/product/<int:pid>')
def product_detail(pid):
    p = Product.query.get_or_404(pid)
    return render_template('product.html', product=p)

# --- API: products ---
@app.route('/api/products')
def api_products():
    products = Product.query.all()
    out = []
    for p in products:
        out.append({
            'id': p.id,
            'title': p.title,
            'price': str(p.price),
            'slug': p.slug,
            'images': [img.image_path for img in p.images]
        })
    return jsonify(out)

# --- Auth ---
@app.route('/register', methods=['GET','POST'])
def register():
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        password = request.form.get('password')
        if User.query.filter_by(email=email).first():
            flash('Email already registered', 'danger')
            return redirect(url_for('register'))
        u = User(name=name, email=email, password_hash=generate_password_hash(password))
        db.session.add(u); db.session.commit()
        flash('Registered. Please login.', 'success')
        return redirect(url_for('login'))
    return render_template('auth/register.html')

@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        pw = request.form.get('password')
        u = User.query.filter_by(email=email).first()
        if not u or not check_password_hash(u.password_hash, pw):
            flash('Invalid credentials', 'danger')
            return redirect(url_for('login'))
        login_user(u)
        return redirect(url_for('index'))
    return render_template('auth/login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))

# --- Admin blueprint simple protection: is_admin flag ---
def admin_required(fn):
    from functools import wraps
    @wraps(fn)
    def wrapper(*a, **kw):
        if not current_user.is_authenticated or not current_user.is_admin:
            flash('Admin access required', 'danger')
            return redirect(url_for('login'))
        return fn(*a, **kw)
    return wrapper

# --- Admin pages ---
@app.route('/admin')
@login_required
@admin_required
def admin_dashboard():
    total_products = Product.query.count()
    total_orders = Order.query.count()
    total_revenue = db.session.query(db.func.sum(Order.total_amount)).scalar() or 0
    recent_orders = Order.query.order_by(Order.created_at.desc()).limit(10).all()
    return render_template('admin/dashboard.html', total_products=total_products,
                           total_orders=total_orders, total_revenue=total_revenue,
                           recent_orders=recent_orders)

@app.route('/admin/products')
@login_required
@admin_required
def admin_products():
    products = Product.query.order_by(Product.created_at.desc()).all()
    return render_template('admin/products.html', products=products)

@app.route('/admin/product/new', methods=['GET','POST'])
@login_required
@admin_required
def admin_product_new():
    if request.method == 'POST':
        title = request.form.get('title')
        description = request.form.get('description')
        price = request.form.get('price') or 0
        stock = request.form.get('stock') or 0
        slug = request.form.get('slug') or str(uuid.uuid4())[:8]
        p = Product(title=title, description=description, price=price, stock=stock, slug=slug)
        db.session.add(p); db.session.commit()
        # handle images
        files = request.files.getlist('images')
        for f in files:
            if f and f.filename:
                filename = f'{uuid.uuid4().hex}_{f.filename}'
                path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                f.save(path)
                rel = f'static/uploads/{filename}'
                img = ProductImage(product_id=p.id, image_path=rel)
                db.session.add(img)
        db.session.commit()
        flash('Product created', 'success')
        return redirect(url_for('admin_products'))
    return render_template('admin/product_form.html')

# --- Checkout (simple, no real payment) ---
@app.route('/checkout', methods=['POST'])
def checkout():
    data = request.form
    # In production: validate, create order, call payment gateway
    # Here we create a local order placeholder
    order = Order(user_id=current_user.id if current_user.is_authenticated else None,
                  total_amount=data.get('total') or 0,
                  payment_status='pending',
                  order_status='pending')
    db.session.add(order); db.session.commit()
    # create items from JSON cart (this example uses a field 'cart_json')
    import json
    cart_json = data.get('cart_json') or '[]'
    try:
        items = json.loads(cart_json)
        for it in items:
            oi = OrderItem(order_id=order.id, product_id=it.get('id'), quantity=it.get('qty'), price=it.get('price'))
            db.session.add(oi)
        db.session.commit()
    except Exception as e:
        print('cart parse error', e)
    return render_template('order_confirm.html', order=order)

# --- Simple utilities ---
@app.context_processor
def inject_cart_count():
    # placeholder: no server-side cart by default
    return dict(cart_count=0)
