from models.product import Category, Product, Review
from models.user import User
from extensions import db
from datetime import datetime, timedelta
from slugify import slugify
import random
from werkzeug.security import generate_password_hash

def create_sample_data():
    # Create categories
    categories = {
        'indoor': Category(
            name='Indoor Plants',
            slug='indoor-plants',
            description='Beautiful plants perfect for indoor spaces'
        ),
        'outdoor': Category(
            name='Outdoor Plants',
            slug='outdoor-plants',
            description='Hardy plants for your garden'
        ),
        'succulents': Category(
            name='Succulents & Cacti',
            slug='succulents-cacti',
            description='Low-maintenance desert plants'
        ),
        'herbs': Category(
            name='Herbs & Vegetables',
            slug='herbs-vegetables',
            description='Edible plants for your home garden'
        )
    }
    
    for category in categories.values():
        db.session.add(category)
    
    # Sample products with plant-specific Unsplash images
    products = [
        {
            'name': 'Monstera Deliciosa',
            'category': categories['indoor'],
            'price': 39.99,
            'stock': 50,
            'description': 'The Swiss Cheese Plant is famous for its quirky natural leaf holes. A beautiful statement plant that can transform any indoor space.',
            'care_instructions': 'Water when top 2-3 inches of soil feels dry. Prefers bright, indirect light and high humidity.',
            'image': 'https://images.unsplash.com/photo-1614594975525-e45190c55d0b?q=80&w=1964&auto=format&fit=crop&ixlib=rb-4.0.3&ixid=M3wxMjA3fDB8MHxwaG90by1wYWdlfHx8fGVufDB8fHx8fA%3D%3D',
            'light_requirement': 'bright',
            'water_frequency': 'medium',
            'difficulty_level': 'beginner',
            'maturity_height': '6-8 feet indoors',
            'is_featured': True
        },
        {
            'name': 'Snake Plant Laurentii',
            'category': categories['indoor'],
            'price': 24.99,
            'stock': 75,
            'description': 'One of the most tolerant houseplants. Perfect for beginners and excellent at purifying air.',
            'care_instructions': 'Tolerates low light and irregular watering. Let soil dry between waterings.',
            'image': 'https://images.unsplash.com/photo-1572688484438-313a6e50c333?ixlib=rb-4.0.3&auto=format&fit=crop&w=800&q=80',
            'light_requirement': 'low',
            'water_frequency': 'low',
            'difficulty_level': 'beginner',
            'maturity_height': '2-4 feet',
            'is_featured': True
        },
        {
            'name': 'Fiddle Leaf Fig',
            'category': categories['indoor'],
            'price': 49.99,
            'stock': 30,
            'description': 'Known for its large, violin-shaped leaves, this striking plant makes a bold statement.',
            'care_instructions': 'Requires consistent care. Keep in bright, indirect light and maintain consistent watering schedule.',
            'image': 'https://images.unsplash.com/photo-1545239705-1564e58b9e4a?q=80&w=1887&auto=format&fit=crop&ixlib=rb-4.0.3&ixid=M3wxMjA3fDB8MHxwaG90by1wYWdlfHx8fGVufDB8fHx8fA%3D%3D',
            'light_requirement': 'bright',
            'water_frequency': 'medium',
            'difficulty_level': 'expert',
            'maturity_height': '6-10 feet indoors',
            'is_featured': True
        },
        {
            'name': 'Peace Lily',
            'category': categories['indoor'],
            'price': 29.99,
            'stock': 60,
            'description': 'Elegant white flowers and glossy leaves make this a classic choice for indoor spaces.',
            'care_instructions': 'Thrives in low to medium light. Water when leaves begin to droop slightly.',
            'image': 'https://images.unsplash.com/photo-1620311497344-bce841c9c060?q=80&w=1965&auto=format&fit=crop&ixlib=rb-4.0.3&ixid=M3wxMjA3fDB8MHxwaG90by1wYWdlfHx8fGVufDB8fHx8fA%3D%3D',
            'light_requirement': 'medium',
            'water_frequency': 'medium',
            'difficulty_level': 'beginner',
            'maturity_height': '1-3 feet',
            'is_featured': False
        },
        {
            'name': 'Echeveria Elegans',
            'category': categories['succulents'],
            'price': 12.99,
            'stock': 100,
            'description': 'A beautiful rosette-forming succulent with powder-blue leaves.',
            'care_instructions': 'Requires well-draining soil and minimal watering. Protect from frost.',
            'image': 'https://images.unsplash.com/photo-1446071103084-c257b5f70672?ixlib=rb-4.0.3&auto=format&fit=crop&w=800&q=80',
            'light_requirement': 'direct',
            'water_frequency': 'low',
            'difficulty_level': 'beginner',
            'maturity_height': '6-8 inches',
            'is_featured': True
        },
        {
            'name': 'Pothos Golden',
            'category': categories['indoor'],
            'price': 18.99,
            'stock': 85,
            'description': 'Trailing vine with heart-shaped green and golden leaves. Perfect for hanging baskets or climbing poles.',
            'care_instructions': 'Versatile and forgiving. Can grow in a variety of light conditions and water when soil feels dry.',
            'image': 'https://images.unsplash.com/photo-1591454371758-644f9d123a81?ixlib=rb-4.0.3&auto=format&fit=crop&w=800&q=80',
            'light_requirement': 'medium',
            'water_frequency': 'medium',
            'difficulty_level': 'beginner',
            'maturity_height': 'Trailing up to 10 feet',
            'is_featured': True
        },
        {
            'name': 'Calathea Orbifolia',
            'category': categories['indoor'],
            'price': 34.99,
            'stock': 40,
            'description': 'Stunning round striped leaves with silvery-green patterns that move throughout the day.',
            'care_instructions': 'Prefers high humidity and indirect light. Use filtered water and keep soil evenly moist.',
            'image': 'https://images.unsplash.com/photo-1602879946327-8b4a148c367d?q=80&w=2070&auto=format&fit=crop&ixlib=rb-4.0.3&ixid=M3wxMjA3fDB8MHxwaG90by1wYWdlfHx8fGVufDB8fHx8fA%3D%3D',
            'light_requirement': 'medium',
            'water_frequency': 'high',
            'difficulty_level': 'intermediate',
            'maturity_height': '2-3 feet',
            'is_featured': False
        }
    ]
    
    # Create products
    for product_data in products:
        product = Product(
            name=product_data['name'],
            slug=slugify(product_data['name']),
            category=product_data['category'],
            price=product_data['price'],
            stock=product_data['stock'],
            description=product_data['description'],
            care_instructions=product_data['care_instructions'],
            image=product_data['image'],
            light_requirement=product_data['light_requirement'],
            water_frequency=product_data['water_frequency'],
            difficulty_level=product_data['difficulty_level'],
            maturity_height=product_data['maturity_height'],
            is_featured=product_data['is_featured']
        )
        db.session.add(product)
    
    db.session.commit()
    
    # Create admin user - ALTERNATIVE VERSION using set_password method - CORRECTED VERSION
    if not User.query.filter_by(email='admin@botanyhaven.com').first():
        admin = User(
            first_name='Admin',
            last_name='User',
            email='admin@botanyhaven.com',
            is_admin=True,
            created_at=datetime.now()
        ) # Changed from date_joined to created_at
        admin.set_password('Robust91!')  # Using the set_password method from User model
        db.session.add(admin)
        db.session.commit()
        print("Admin user created: admin@botanyhaven.com / Robust91!")
    
    # Create sample reviews
    sample_reviews = [
        ('Great plant! Growing well in my living room.', 5),
        ('Arrived in perfect condition. Very happy with my purchase.', 5),
        ('Good plant but needs more care than expected.', 4),
        ('Beautiful addition to my collection.', 5),
        ('Smaller than expected but healthy.', 3),
        ('Amazing quality and fast shipping!', 5)
    ]
    
    # Add reviews for each product
    products = Product.query.all()
    users = User.query.all()
    
    for product in products:
        # Add 3-5 random reviews for each product
        for _ in range(random.randint(3, 5)):
            review_text, rating = random.choice(sample_reviews)
            user = random.choice(users)
            
            review = Review(
                product=product,
                user=user,
                rating=rating,
                comment=review_text,
                created_at=datetime.now() - timedelta(days=random.randint(1, 60))
            )
            db.session.add(review)
    
    db.session.commit()
