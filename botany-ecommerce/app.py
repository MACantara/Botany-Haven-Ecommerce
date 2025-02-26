import os
from flask import Flask, render_template, request, redirect, url_for, session, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from extensions import db, login_manager, csrf, migrate
from flask_mail import Mail
from utils.sample_data import create_sample_data
import jinja2
from markupsafe import Markup

mail = Mail()

# Custom filter for nl2br
def nl2br(value):
    if not value:
        return ""
    return Markup(value.replace('\n', '<br>\n'))

def create_app(test_config=None):
    # Create Flask app
    app = Flask(__name__)
    
    # Add custom Jinja2 filters
    app.jinja_env.filters['nl2br'] = nl2br
    
    # Configure app
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', os.urandom(24))
    app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URI', 'sqlite:///botany_shop.db')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    # Mail configuration
    app.config['MAIL_SERVER'] = os.environ.get('MAIL_SERVER', 'smtp.gmail.com')
    app.config['MAIL_PORT'] = int(os.environ.get('MAIL_PORT', 587))
    app.config['MAIL_USE_TLS'] = os.environ.get('MAIL_USE_TLS', 'True').lower() in ['true', 'yes', '1']
    app.config['MAIL_USERNAME'] = os.environ.get('MAIL_USERNAME', None)
    app.config['MAIL_PASSWORD'] = os.environ.get('MAIL_PASSWORD', None)
    app.config['MAIL_DEFAULT_SENDER'] = os.environ.get('MAIL_DEFAULT_SENDER', 'noreply@botanyhaven.com')
    
    # Apply test config if provided
    if test_config:
        app.config.update(test_config)
    
    # Initialize extensions with app
    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)
    migrate.init_app(app, db)
    mail.init_app(app)
    
    # Ensure instance folder exists
    try:
        os.makedirs(app.instance_path)
    except OSError:
        pass

    # Import models after db initialization
    from models.user import User
    from models.address import Address
    from models.product import Product, Category, Review
    from models.order import Order, OrderItem, OrderStatus, PaymentMethod
    
    # Register blueprints
    from routes.main import main_bp
    from routes.auth import auth_bp
    from routes.products import products_bp
    from routes.cart import cart_bp
    from routes.orders import orders_bp
    from routes.admin import admin_bp
    
    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(products_bp, url_prefix='/products')
    app.register_blueprint(cart_bp, url_prefix='/cart')
    app.register_blueprint(orders_bp, url_prefix='/orders')
    app.register_blueprint(admin_bp, url_prefix='/admin')
    
    # Error handlers
    @app.errorhandler(404)
    def page_not_found(e):
        return render_template('errors/404.html'), 404
    
    @app.errorhandler(500)
    def internal_server_error(e):
        return render_template('errors/500.html'), 500
    
    # Replace before_first_request with setup function
    def setup_app(app):
        with app.app_context():
            db.create_all()
            
            # Check if we need to create sample data
            if not Product.query.first():
                create_sample_data()
    
    # Register CLI commands
    from commands import create_admin
    app.cli.add_command(create_admin)
    
    # Call setup function during initialization
    with app.app_context():
        setup_app(app)
    
    return app

# For running the app directly
if __name__ == '__main__':
    app = create_app()
    app.run(debug=True)
