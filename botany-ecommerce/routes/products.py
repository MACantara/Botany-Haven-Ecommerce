from flask import Blueprint, render_template, request, redirect, url_for, flash, abort
from models.product import Product, Category, Review
from forms.product_forms import ReviewForm
from flask_login import current_user, login_required
from extensions import db
from sqlalchemy import desc, asc

products_bp = Blueprint('products', __name__)

@products_bp.route('/')
def index():
    """Display product listings with optional filtering and pagination"""
    # Get query parameters
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 12, type=int)  # Number of products per page
    category_slug = request.args.get('category')
    sort = request.args.get('sort', 'featured')
    search = request.args.get('search')

    # Base query
    query = Product.query
    
    # Apply category filter
    category = None
    if category_slug:
        category = Category.query.filter_by(slug=category_slug).first_or_404()
        query = query.filter_by(category_id=category.id)
    
    # Apply search filter
    if search:
        search_term = f"%{search}%"
        query = query.filter(
            (Product.name.ilike(search_term)) |
            (Product.description.ilike(search_term))
        )
    
    # Apply sorting
    if sort == 'price_low':
        query = query.order_by(Product.price.asc())
    elif sort == 'price_high':
        query = query.order_by(Product.price.desc())
    elif sort == 'newest':
        query = query.order_by(Product.created_at.desc())
    elif sort == 'rating':
        # This would require a more complex query with join and subquery for accurate rating sorting
        query = query.order_by(Product.is_featured.desc(), Product.name.asc())
    else:  # 'featured' or default
        query = query.order_by(Product.is_featured.desc(), Product.name.asc())
    
    # Apply pagination
    products = query.paginate(page=page, per_page=per_page, error_out=False)
    
    # Get all categories for the sidebar filter
    categories = Category.query.all()
    
    return render_template('products/index.html',
                           products=products,
                           category=category,
                           categories=categories,
                           sort=sort,
                           search=search)

@products_bp.route('/<slug>')
def detail(slug):
    """Display product details by slug"""
    product = Product.query.filter_by(slug=slug).first_or_404()
    return render_template('products/detail.html', product=product)

@products_bp.route('/<int:product_id>/reviews/new', methods=['POST'])
def add_review(product_id):
    """Add a review for a product"""
    # This would be implemented with a form and user authentication
    pass
