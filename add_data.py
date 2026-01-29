from app import app, db, Product
from app import app, db, Product, ProductImage
with app.app_context():
    # ১. প্রথমে পণ্যটি তৈরি করুন
    new_p = Product(
        name="Luxeveil Royal Dress",
        price=8500,
        image_url="/static/dress_main.jpg", # এটি হবে কভার ফটো
        description="Premium Quality Silk Fabric"
    )
    db.session.add(new_p)
    db.session.commit() # আইডি জেনারেট করার জন্য আগে সেভ করতে হবে

    # ২. এবার অতিরিক্ত ছবিগুলো যোগ করুন
    img1 = ProductImage(image_url="/static/dress_side.jpg", product_id=new_p.id)
    img2 = ProductImage(image_url="/static/dress_back.jpg", product_id=new_p.id)
    
    db.session.add_all([img1, img2])
    db.session.commit()
    print("পণ্য এবং অতিরিক্ত ছবিগুলো সফলভাবে যুক্ত হয়েছে!")

with app.app_context():
    with app.app_context():
    db.drop_all() # পুরনো টেবিল মুছে ফেলবে
    db.create_all() # নতুন করে 'discount' কলামসহ টেবিল তৈরি করবে
    # এরপর আপনার বাকি প্রোডাক্ট যোগ করার কোড...
    # পুরনো প্রোডাক্ট মুছে ফেলে নতুন করে সাজাতে চাইলে নিচের লাইনটি ব্যবহার করতে পারেন (ঐচ্ছিক)
    # db.session.query(Product).delete() 

    # ১. প্রোমোশন সহ প্রোডাক্ট (১৫% অফ)
    p1 = Product(
        name="Luxeveil Royal Summer Collection",
        price=8500,
        discount=15, # ১৫% অফ দেখাবে
        description="Premium quality fabric with London design. Perfect for royal summer outings.",
        image_url="/static/summer_dress.jpg", # নিশ্চিত করুন এই নামে ছবি আছে
        status="Promotion"
    )

    # ২. সোল্ড আউট প্রোডাক্ট (যাতে ওয়েবসাইটের বৈচিত্র্য ফুটে ওঠে)
    p2 = Product(
        name="Classic Silk Evening Gown",
        price=12000,
        discount=0,
        description="Limited edition silk gown. Pure elegance.",
        image_url="/static/gown.jpg",
        status="Sold"
    )

    # ৩. রেগুলার প্রিমিয়াম প্রোডাক্ট
    p3 = Product(
        name="London Chic Floral Dress",
        price=6200,
        discount=0,
        description="Comfortable and stylish floral dress for every occasion.",
        image_url="/static/floral.jpg",
        status="Available"
    )

    # ডাটাবেসে সেভ করা
    db.session.add_all([p1, p2, p3])
    db.session.commit()

    print("অভিনন্দন! আপনার প্রিমিয়াম প্রোডাক্টগুলো সফলভাবে যুক্ত হয়েছে।")