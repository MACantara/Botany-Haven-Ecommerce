from flask import Blueprint, render_template, request, flash, redirect, url_for
from models.product import Product, Category, LIGHT_REQUIREMENTS, WATER_FREQUENCIES, DIFFICULTY_LEVELS
from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, EmailField
from wtforms.validators import DataRequired, Email

main_bp = Blueprint('main', __name__)

class ContactForm(FlaskForm):
    name = StringField('Name', validators=[DataRequired()])
    email = EmailField('Email', validators=[DataRequired(), Email()])
    subject = StringField('Subject', validators=[DataRequired()])
    message = TextAreaField('Message', validators=[DataRequired()])

@main_bp.route('/')
def index():
    """Home page"""
    featured_products = Product.query.filter_by(is_featured=True).limit(8).all()
    categories = Category.query.all()
    
    return render_template('index.html', 
                          featured_products=featured_products, 
                          categories=categories,
                          LIGHT_REQUIREMENTS=LIGHT_REQUIREMENTS,
                          WATER_FREQUENCIES=WATER_FREQUENCIES,
                          DIFFICULTY_LEVELS=DIFFICULTY_LEVELS)

@main_bp.route('/about')
def about():
    """Render the about page"""
    return render_template('about.html')

@main_bp.route('/contact', methods=['GET', 'POST'])
def contact():
    form = ContactForm()
    if request.method == 'POST' and form.validate_on_submit():
        # Process form data here (could save to database or send email)
        # For demonstration purposes just show a success message
        flash('Thank you for your message! We will get back to you shortly.', 'success')
        return redirect(url_for('main.contact'))
    return render_template('contact.html', form=form)

@main_bp.route('/faq')
def faq():
    return render_template('faq.html')

@main_bp.route('/shipping-policy')
def shipping_policy():
    """Render the shipping policy page"""
    return render_template('policies/shipping.html')

@main_bp.route('/returns-policy')
def returns_policy():
    """Render the returns and refunds policy page"""
    return render_template('policies/returns.html')
