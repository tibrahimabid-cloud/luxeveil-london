import os
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, session, jsonify, flash
from flask_sqlalchemy import SQLAlchemy
from werkzeug.utils import secure_filename
from flask import jsonify

app = Flask(__name__)
app.secret_key = "luxeveil_london_ultra_premium_key"

# ১. কনফিগারেশন [cite: 2026-01-21]
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///luxeveil.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = 'static/uploads'
app.config['ALLOWED_EXTENSIONS'] = {'png', 'jpg', 'jpeg', 'webp'}

db = SQLAlchemy(app)

# ২. ডাটাবেজ মডেল
class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    price = db.Column(db.Integer, nullable=False)
    discount = db.Column(db.Integer, default=0)
    description = db.Column(db.Text)
    image_url = db.Column(db.String(500))
    status = db.Column(db.String(20), default="Available")
    date_added = db.Column(db.DateTime, default=datetime.utcnow)
    images = db.relationship('ProductImage', backref='product', lazy=True, cascade="all, delete-orphan") 

class ProductImage(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    image_url = db.Column(db.String(500), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey('product.id'), nullable=False)

# Product মডেলে এই লাইনটি যোগ করুন যাতে সব ছবি লিঙ্ক থাকে
# class Product(db.Model):
#     ... (আগের কোড)
   

class HeroSection(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), default="Refined Apparel, Timeless Style")
    subtitle = db.Column(db.String(100), default="AUTUMN / WINTER 2026")
    description = db.Column(db.Text, default="Experience the perfect blend of classic elegance...")
    image_url = db.Column(db.String(300), default="/static/hero_bg.jpg")

class Order(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    customer_name = db.Column(db.String(100))
    phone = db.Column(db.String(20))
    email = db.Column(db.String(100), nullable=True) # এটি optional তাই nullable=True
    address = db.Column(db.Text)
    total_price = db.Column(db.Integer)
    status = db.Column(db.String(20), default="Pending")
    date_ordered = db.Column(db.DateTime, default=datetime.utcnow)

with app.app_context():
    db.create_all()

    # আপনার python ফাইলে এটি চালিয়ে আপডেট করে নিতে পারেন


# ৩. হেল্পার ফাংশন
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

# ৪. রুটস (Routes)
# হোম পেজ রুট - যা ডাটাবেজ থেকে হিরো সেকশন লোড করবে [cite: 2026-01-25]
@app.route('/')
def index():
    products = Product.query.all()
    hero = HeroSection.query.first() # ডাটাবেজ থেকে হিরো ডাটা ধরা [cite: 2026-01-25]
    
    # যদি ডাটাবেজ খালি থাকে তবে একটি ডিফল্ট হিরো ডাটা তৈরি করা
    if not hero:
        hero = HeroSection(
            title="Refined Apparel, Timeless Style",
            subtitle="AUTUMN / WINTER 2026",
            description="Experience the perfect blend of classic elegance and modern comfort with Luxeveil London.",
            image_url="/static/hero_bg.jpg"
        )
        db.session.add(hero)
        db.session.commit()
        
    return render_template('index.html', products=products, hero=hero)

# অ্যাডমিন প্যানেল থেকে হিরো সেকশন আপডেট করার রুট [cite: 2026-01-25]
@app.route('/update_hero', methods=['POST'])
def update_hero():
    hero = HeroSection.query.first()
    file = request.files.get('hero_image')
    
    if file and file.filename != '':
        filename = file.filename.lower()
        # যদি ভিডিও ফাইল হয়
        if filename.endswith(('.mp4', '.webm')):
            file.save('static/hero_video.mp4')
            hero.image_url = '/static/hero_video.mp4'
        # যদি ছবি হয় [cite: 2026-01-21]
        else:
            file.save('static/hero_bg.jpg')
            hero.image_url = '/static/hero_bg.jpg'
            
        db.session.commit()
    return redirect('/royal-dashboard')

@app.route('/royal-admin-login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        if request.form.get('identifier') == "admin@luxeveil.com" and request.form.get('password') == "luxeveil786":
            session['admin_logged_in'] = True
            return redirect(url_for('admin_dashboard'))
        flash("Invalid Credentials, Your Majesty.")
    return render_template('admin_login.html')

@app.route('/royal-dashboard')
def admin_dashboard():
    if not session.get('admin_logged_in'):
        return redirect(url_for('admin_login'))
    products = Product.query.order_by(Product.date_added.desc()).all()
    orders = Order.query.order_by(Order.date_ordered.desc()).all()
    return render_template('admin_dashboard.html', products=products, orders=orders)

@app.route('/add_product', methods=['POST'])
def add_product():
    if not session.get('admin_logged_in'):
        return redirect(url_for('admin_login'))

    # ১. সব ছবি লিস্ট আকারে নেওয়া
    files = request.files.getlist('product_images') # HTML input-এর name 'product_images' হতে হবে
    
    # ২. প্রথমে পণ্যের সাধারণ তথ্য দিয়ে অবজেক্ট তৈরি করা
    new_p = Product(
        name=request.form.get('name'),
        price=int(request.form.get('price')),
        discount=int(request.form.get('discount') or 0),
        description=request.form.get('description'),
        status=request.form.get('status')
    )
    db.session.add(new_p)
    db.session.commit() # আইডি জেনারেট করার জন্য আগে একবার সেভ করা হলো

    # ৩. ছবিগুলো লুপের মাধ্যমে সেভ করা
    base_dir = os.path.abspath(os.path.dirname(__file__))
    upload_path = os.path.join(base_dir, 'static', 'uploads')
    
    if not os.path.exists(upload_path):
        os.makedirs(upload_path) 

    for index, file in enumerate(files):
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            full_path = os.path.join(upload_path, filename)
            file.save(full_path)
            db_image_path = f"/static/uploads/{filename}"

            # প্রথম ছবিটিকে মূল ইমেজ হিসেবে সেট করা
            if index == 0:
                new_p.image_url = db_image_path
            
            # সব ছবিকে ProductImage টেবিলে সেভ করা
            new_extra_img = ProductImage(image_url=db_image_path, product_id=new_p.id)
            db.session.add(new_extra_img)

    db.session.commit()
    flash("প্রোডাক্ট এবং সব ছবি সফলভাবে আপলোড হয়েছে!")
    return redirect(url_for('admin_dashboard'))

@app.route('/delete_product/<int:id>')
def delete_product(id):
    if not session.get('admin_logged_in'):
        return redirect(url_for('admin_login'))
    
    p = Product.query.get_or_404(id)
    try:
        db.session.delete(p)
        db.session.commit() # এটি না দিলে ডাটাবেজ থেকে মুছবে না
        flash("সফলভাবে মুছে ফেলা হয়েছে!")
    except:
        db.session.rollback()
        flash("মুছতে সমস্যা হয়েছে।")
        
    return redirect(url_for('admin_dashboard'))

@app.route('/logout')
def logout():
    session.pop('admin_logged_in', None)
    return redirect(url_for('index'))
# ১. অর্ডারের স্ট্যাটাস পরিবর্তন (Complete/Pending)
@app.route('/update_order_status/<int:id>/<string:status>')
def update_order_status(id, status):
    if not session.get('admin_logged_in'): return redirect(url_for('admin_login'))
    order = Order.query.get(id)
    if order:
        order.status = status
        db.session.commit()
        flash(f"অর্ডারটি {status} হিসেবে মার্ক করা হয়েছে।")
    return redirect(url_for('admin_dashboard'))

# ২. অর্ডার রিমুভ করা
@app.route('/delete_order/<int:id>')
def delete_order(id):
    if not session.get('admin_logged_in'): return redirect(url_for('admin_login'))
    order = Order.query.get(id)
    if order:
        db.session.delete(order)
        db.session.commit()
        flash("অর্ডারটি মুছে ফেলা হয়েছে।")
    return redirect(url_for('admin_dashboard'))

# ৩. প্রোডাক্টের স্ট্যাটাস পরিবর্তন (Sold/Available)
@app.route('/toggle_product_status/<int:id>')
def toggle_product_status(id):
    if not session.get('admin_logged_in'): return redirect(url_for('admin_login'))
    p = Product.query.get(id)
    if p:
        p.status = "Sold" if p.status == "Available" else "Available"
        db.session.commit()
    return redirect(url_for('admin_dashboard'))
# চেকআউট পেজ এবং অর্ডার প্লেস করার লজিক
@app.route('/checkout', methods=['GET', 'POST'])
def checkout():
    if 'cart' not in session or not session['cart']:
        flash("আপনার কার্ট বর্তমানে খালি আছে।")
        return redirect(url_for('home'))

    # কার্টে থাকা পণ্যগুলোর মোট দাম বের করা
    cart_items = Product.query.filter(Product.id.in_(session['cart'])).all()
    total = sum(item.price for item in cart_items)

    if request.method == 'POST':
        # কাস্টমারের তথ্য সংগ্রহ করা
        customer_name = request.form.get('name')
        phone = request.form.get('phone')
        address = request.form.get('address')

        # নতুন অর্ডার তৈরি করা [cite: 2026-01-24]
        new_order = Order(
            customer_name=customer_name,
            phone=phone,
            address=address,
            total_price=total,
            status="Pending"
        )
        db.session.add(new_order)
        db.session.commit()

        # অর্ডার শেষে কার্ট খালি করে দেওয়া
        session.pop('cart', None)
        flash("আপনার অর্ডারটি সফলভাবে গ্রহণ করা হয়েছে! আমরা শীঘ্রই যোগাযোগ করব।")
        return render_template('order_success.html', name=customer_name)

    return render_template('checkout.html', products=cart_items, total=total)
# ১. প্রোডাক্ট ডিটেইলস দেখা
@app.route('/product/<int:id>')
def product_details(id):
    product = Product.query.get_or_404(id) # ডাটাবেজ থেকে প্রোডাক্ট আনা হচ্ছে
    # নিচের লাইনে 'product=product' অংশটুকু অবশ্যই থাকতে হবে
    return render_template('product_details.html', product=product)

# ২. কার্টে পণ্য যোগ করা
@app.route('/add_to_cart/<int:id>')
def add_to_cart(id):
    if 'cart' not in session:
        session['cart'] = []
    
    # সেশনে কার্ট আপডেট করা
    cart = session['cart']
    if id not in cart:
        cart.append(id)
        session['cart'] = cart
        flash("পণ্যটি আপনার কার্টে যোগ করা হয়েছে!")
    return redirect(request.referrer or url_for('home'))

# ৩. কার্ট পেজ ভিউ করা
@app.route('/cart')

def view_cart():

    if 'cart' not in session or not session['cart']:

        return render_template('cart.html', products=[], total=0)

    

    products = Product.query.filter(Product.id.in_(session['cart'])).all()

    total = sum(p.price for p in products)

    return render_template('cart.html', products=products, total=total)


# ৪. উইশলিস্ট/হার্ট আইকন (Simple Logic)
@app.route('/wishlist/add/<int:id>')
def add_to_wishlist(id):
    flash("পণ্যটি উইশলিস্টে যুক্ত হয়েছে (ফিচারটি ডেভেলপ হচ্ছে)")
    return redirect(url_for('home'))
@app.route('/toggle_cart/<int:id>', methods=['POST'])
def toggle_cart(id):
    if 'cart' not in session:
        session['cart'] = []
    
    cart = session['cart']
    if id in cart:
        cart.remove(id)
        action = "removed"
    else:
        cart.append(id)
        action = "added"
    
    session['cart'] = cart
    session.modified = True
    return jsonify({'action': action, 'count': len(cart)})
@app.route('/clear_cart')
def clear_cart():
    session.pop('cart', None)
    session.modified = True
    return "কার্ট পরিষ্কার হয়েছে! এখন হোম পেজে গিয়ে রিফ্রেশ দিন।"
@app.route('/search')
def search():
    query = request.args.get('q')
    if query:
        # পণ্যের নাম বা ডেসক্রিপশনে সার্চ করা শব্দ আছে কি না তা চেক করবে
        results = Product.query.filter(
            (Product.name.icontains(query)) | 
            (Product.description.icontains(query))
        ).all()
    else:
        results = []
    return render_template('search_results.html', products=results, query=query)

if __name__ == '__main__':
    with app.app_context():
        db.create_all()  # এটি নতুন করে সব টেবিল ও কলাম তৈরি করবে [cite: 2026-01-21]
    app.run(debug=True)