from extensions import db
from datetime import datetime
from slugify import slugify

class Category(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), unique=True, nullable=False)
    slug = db.Column(db.String(100), unique=True, nullable=False)
    description = db.Column(db.Text, nullable=True)
    
    # Relationships
    products = db.relationship('Product', backref='category', lazy=True)
    
    def __repr__(self):
        return f'<Category {self.name}>'


class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    slug = db.Column(db.String(120), unique=True, nullable=False)
    price = db.Column(db.Float, nullable=False)
    stock = db.Column(db.Integer, default=0)
    description = db.Column(db.Text, nullable=True)
    care_instructions = db.Column(db.Text, nullable=True)
    image = db.Column(db.String(200), nullable=True, default='default_plant.jpg')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_featured = db.Column(db.Boolean, default=False)
    category_id = db.Column(db.Integer, db.ForeignKey('category.id'), nullable=False)
    
    # Plant-specific attributes
    light_requirement = db.Column(db.String(50), nullable=True)  # e.g. "Full Sun", "Partial Shade"
    water_frequency = db.Column(db.String(50), nullable=True)    # e.g. "Daily", "Weekly"
    difficulty_level = db.Column(db.String(20), nullable=True)   # e.g. "Beginner", "Expert"
    maturity_height = db.Column(db.String(50), nullable=True)    # e.g. "10-12 inches"
    
    # Relationships
    reviews = db.relationship('Review', backref='product', lazy=True)
    order_items = db.relationship('OrderItem', back_populates='product', lazy=True)
    
    @property
    def average_rating(self):
        if not self.reviews or len(self.reviews) == 0:
            return 0
        return sum(review.rating for review in self.reviews) / len(self.reviews)
    
    @property
    def short_description(self):
        """Return a shortened version of the description"""
        if not self.description:
            return ""
        limit = 65  # Character limit
        return (self.description[:limit] + '...') if len(self.description) > limit else self.description
    
    @property
    def formatted_light_requirement(self):
        """Return formatted light requirement string"""
        return LIGHT_REQUIREMENTS.get(self.light_requirement, self.light_requirement)
    
    @property
    def formatted_water_frequency(self):
        """Return formatted water frequency string"""
        return WATER_FREQUENCIES.get(self.water_frequency, self.water_frequency)
    
    @property
    def formatted_difficulty(self):
        """Return formatted difficulty string"""
        return DIFFICULTY_LEVELS.get(self.difficulty_level, self.difficulty_level)
    
    @property
    def in_stock(self):
        """Check if product is in stock"""
        return self.stock > 0
    
    def __repr__(self):
        return f'<Product {self.name}>'


class Review(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    product_id = db.Column(db.Integer, db.ForeignKey('product.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    rating = db.Column(db.Integer, nullable=False)  # 1-5 stars
    comment = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<Review {self.id} - {self.rating} stars>'

LIGHT_REQUIREMENTS = {
    'low': 'Low Light',
    'medium': 'Medium Light',
    'bright': 'Bright Indirect Light',
    'direct': 'Direct Sunlight'
}

WATER_FREQUENCIES = {
    'low': 'Every 2-3 weeks',
    'medium': 'Weekly',
    'high': '2-3 times per week'
}

DIFFICULTY_LEVELS = {
    'beginner': 'Beginner Friendly',
    'intermediate': 'Intermediate Care',
    'expert': 'Expert Care Required'
}
