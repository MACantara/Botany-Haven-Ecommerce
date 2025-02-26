from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from models.user import User
from models.product import Product, Category
from models.order import Order, OrderStatus
from forms.admin_forms import ProductForm, CategoryForm, OrderStatusForm
from extensions import db
from datetime import datetime, timedelta
from slugify import slugify
import os
from werkzeug.utils import secure_filename

admin_bp = Blueprint('admin', __name__)

# Admin access decorator
def admin_required(func):
    @login_required
    def decorated_view(*args, **kwargs):
        if not current_user.is_admin:
            flash('You do not have permission to access this page.', 'danger')
            return redirect(url_for('main.index'))
        return func(*args, **kwargs)
    
    # Preserve the original function's name and docstring
    decorated_view.__name__ = func.__name__
    decorated_view.__doc__ = func.__doc__
    
    return decorated_view

# Dashboard
@admin_bp.route('/')
@admin_required
def dashboard():
    # Get counts for dashboard stats
    product_count = Product.query.count()
    order_count = Order.query.count()
    user_count = User.query.filter(User.is_admin == False).count()
    
    # Get recent orders
    recent_orders = Order.query.order_by(Order.date_ordered.desc()).limit(5).all()
    
    # Get sales data for the last 7 days
    today = datetime.now().date()
    one_week_ago = today - timedelta(days=7)
    
    orders_this_week = Order.query.filter(
        Order.date_ordered >= one_week_ago,
        Order.status != OrderStatus.CANCELED.value
    ).all()
    
    # Calculate daily sales
    daily_sales = {}
    for i in range(7):
        day = today - timedelta(days=i)
        day_str = day.strftime('%Y-%m-%d')
        daily_sales[day_str] = 0
    
    # Populate sales data
    total_revenue = 0
    for order in orders_this_week:
        order_date = order.date_ordered.strftime('%Y-%m-%d')
        if order_date in daily_sales:
            daily_sales[order_date] += order.total_price
            total_revenue += order.total_price
    
    # Format for chart
    sales_dates = list(reversed(list(daily_sales.keys())))
    sales_values = [daily_sales[date] for date in sales_dates]
    
    # Format dates for display
    sales_dates = [datetime.strptime(date, '%Y-%m-%d').strftime('%b %d') for date in sales_dates]
    
    # Low stock products
    low_stock_products = Product.query.filter(Product.stock < 5, Product.stock > 0).all()
    
    # Pending orders
    pending_orders = Order.query.filter(Order.status == OrderStatus.PENDING.value).count()
    
    return render_template('admin/dashboard.html',
                           product_count=product_count,
                           order_count=order_count,
                           user_count=user_count,
                           recent_orders=recent_orders,
                           sales_dates=sales_dates,
                           sales_values=sales_values,
                           total_revenue=total_revenue,
                           low_stock_products=low_stock_products,
                           pending_orders=pending_orders)

@admin_bp.route('/analytics')
@admin_required
def analytics():
    import json  # Import for debugging
    from decimal import Decimal  # Import for handling Decimal types
    
    # Helper function to ensure all values are JSON serializable
    def ensure_serializable(obj):
        if isinstance(obj, (int, float, str, bool, type(None))):
            return obj
        elif isinstance(obj, Decimal):
            return float(obj)
        elif isinstance(obj, list):
            return [ensure_serializable(item) for item in obj]
        elif isinstance(obj, dict):
            return {str(k): ensure_serializable(v) for k, v in obj.items()}
        elif hasattr(obj, '__str__'):
            return str(obj)
        else:
            return repr(obj)
    
    # Get time period from query params, default to 30 days
    time_period = request.args.get('period', '30')
    days = int(time_period)
    end_date = datetime.now()
    start_date = end_date - timedelta(days=days)
    
    # Start of previous period for comparison
    prev_start_date = start_date - timedelta(days=days)
    
    # Get orders in the current period
    current_orders = Order.query.filter(
        Order.date_ordered >= start_date,
        Order.date_ordered <= end_date,
        Order.status != OrderStatus.CANCELED.value
    ).all()
    
    # Get orders in the previous period
    previous_orders = Order.query.filter(
        Order.date_ordered >= prev_start_date,
        Order.date_ordered < start_date,
        Order.status != OrderStatus.CANCELED.value
    ).all()
    
    # Calculate current period metrics
    total_sales = sum(order.total_price for order in current_orders) if current_orders else 0
    order_count = len(current_orders)
    avg_order = total_sales / order_count if order_count else 0
    
    # Calculate previous period metrics for trends
    prev_total_sales = sum(order.total_price for order in previous_orders) if previous_orders else 0
    prev_order_count = len(previous_orders)
    prev_avg_order = prev_total_sales / prev_order_count if prev_order_count else 0
    
    # Calculate trends (percentage change)
    sales_trend = ((total_sales - prev_total_sales) / prev_total_sales * 100) if prev_total_sales else 0
    orders_trend = ((order_count - prev_order_count) / prev_order_count * 100) if prev_order_count else 0
    avg_trend = ((avg_order - prev_avg_order) / prev_avg_order * 100) if prev_avg_order else 0
    
    # Daily sales data for chart
    # Create a date range for the period
    date_range = [(end_date - timedelta(days=i)).strftime('%Y-%m-%d') for i in range(days)]
    date_range.reverse()  # Oldest first
    
    # Format the dates for display (use strings)
    formatted_dates = [(end_date - timedelta(days=i)).strftime('%b %d') for i in range(days)]
    formatted_dates.reverse()  # Oldest first
    
    # Initialize daily sales dict
    daily_sales = {date: 0 for date in date_range}
    
    # Populate sales data
    for order in current_orders:
        order_date = order.date_ordered.strftime('%Y-%m-%d')
        if order_date in daily_sales:
            daily_sales[order_date] += order.total_price
    
    # Daily sales values in the same order as dates
    sales_values = []
    for date in date_range:
        # Ensure each value is a float, not a complex object
        try:
            value = float(daily_sales[date])
        except (ValueError, TypeError):
            value = 0.0
        sales_values.append(value)
    
    # Top selling products
    # Get all order items from current period
    order_items = []
    for order in current_orders:
        order_items.extend(order.items)
    
    # Count quantities by product
    product_quantities = {}
    for item in order_items:
        product_id = item.product_id
        if product_id in product_quantities:
            product_quantities[product_id] += item.quantity
        else:
            product_quantities[product_id] = item.quantity
    
    # Prepare top products data
    top_product_labels = []
    top_product_values = []
    
    # Get top 5 products
    if product_quantities:
        top_product_ids = sorted(product_quantities.keys(), key=lambda x: product_quantities[x], reverse=True)[:5]
        for prod_id in top_product_ids:
            product = Product.query.get(prod_id)
            if product:
                top_product_labels.append(str(product.name))  # Ensure it's a string
                top_product_values.append(int(product_quantities[prod_id]))  # Ensure it's an int
    
    # Sales by category
    category_sales = {}
    for item in order_items:
        product = Product.query.get(item.product_id)
        if product:
            category_id = product.category_id
            category = Category.query.get(category_id)
            if category:
                category_name = str(category.name)  # Ensure it's a string
                if category_name in category_sales:
                    category_sales[category_name] += float(item.price * item.quantity)
                else:
                    category_sales[category_name] = float(item.price * item.quantity)
    
    # Convert categories to lists
    category_labels = [str(k) for k in category_sales.keys()]
    category_values = [float(v) for v in category_sales.values()]
    
    # Order status distribution
    status_counts = {}
    for order in Order.query.all():
        # Get status as string and capitalize it
        status_str = str(order.status).capitalize()
        if status_str in status_counts:
            status_counts[status_str] += 1
        else:
            status_counts[status_str] = 1
    
    # Convert status to lists
    status_labels = list(status_counts.keys())
    status_values = list(status_counts.values())
    
    # Ensure all values are primitive types
    for i, val in enumerate(status_values):
        status_values[i] = int(val)
    
    # Estimate conversion rate
    total_visits = order_count * 20
    conversion_rate = (order_count / total_visits) * 100 if total_visits else 0
    prev_visits = prev_order_count * 20
    prev_conversion = (prev_order_count / prev_visits) * 100 if prev_visits else 0
    conversion_trend = ((conversion_rate - prev_conversion) / prev_conversion * 100) if prev_conversion else 0
    
    # Prepare data for template with explicit type conversions
    analytics_data = {
        'sales': {
            'total': float(total_sales),
            'trend': float(sales_trend),
            'labels': formatted_dates,  # Already strings
            'values': sales_values      # Already floats
        },
        'orders': {
            'count': int(order_count),
            'trend': float(orders_trend)
        },
        'avg_order': {
            'value': float(avg_order),
            'trend': float(avg_trend)
        },
        'conversion': {
            'rate': float(conversion_rate),
            'trend': float(conversion_trend)
        },
        'products': {
            'labels': top_product_labels,  # Already strings
            'values': top_product_values   # Already integers
        },
        'categories': {
            'labels': category_labels,  # Already strings
            'values': category_values   # Already floats
        },
        'statuses': {
            'labels': status_labels,   # Already strings
            'values': status_values    # Already integers
        }
    }
    
    # Final safety check - make ALL values JSON serializable
    serializable_data = ensure_serializable(analytics_data)
    
    # Debug - validate that it's actually serializable
    try:
        json.dumps(serializable_data)
        print("Data is fully serializable!")
    except TypeError as e:
        print(f"ERROR: Data is not serializable: {e}")
        # Provide a simplified analytics_data as fallback
        serializable_data = {
            'sales': {'total': 0, 'trend': 0, 'labels': [], 'values': []},
            'orders': {'count': 0, 'trend': 0},
            'avg_order': {'value': 0, 'trend': 0},
            'conversion': {'rate': 0, 'trend': 0},
            'products': {'labels': [], 'values': []},
            'categories': {'labels': [], 'values': []},
            'statuses': {'labels': [], 'values': []}
        }
    
    return render_template('admin/analytics.html', data=serializable_data, selected_period=time_period)

# Products
@admin_bp.route('/products')
@admin_required
def products():
    products = Product.query.all()
    return render_template('admin/products/index.html', products=products)

@admin_bp.route('/products/create', methods=['GET', 'POST'])
@admin_required
def create_product():
    form = ProductForm()
    # Populate category choices
    form.category_id.choices = [(c.id, c.name) for c in Category.query.all()]
    
    if form.validate_on_submit():
        # Generate slug from name
        slug = slugify(form.name.data)
        
        # Check if slug exists
        existing_product = Product.query.filter_by(slug=slug).first()
        if existing_product:
            # Append a number to make the slug unique
            count = 1
            new_slug = f"{slug}-{count}"
            while Product.query.filter_by(slug=new_slug).first():
                count += 1
                new_slug = f"{slug}-{count}"
            slug = new_slug
        
        # Handle image upload if provided
        image_path = None
        if form.image.data:
            filename = secure_filename(form.image.data.filename)
            # Save to static/uploads directory
            upload_dir = os.path.join('static', 'uploads')
            if not os.path.exists(upload_dir):
                os.makedirs(upload_dir)
            image_path = os.path.join('uploads', filename)
            form.image.data.save(os.path.join('static', image_path))
        
        # Create product
        product = Product(
            name=form.name.data,
            slug=slug,
            price=form.price.data,
            stock=form.stock.data,
            description=form.description.data,
            care_instructions=form.care_instructions.data,
            category_id=form.category_id.data,
            image=image_path,
            is_featured=form.is_featured.data,
            light_requirement=form.light_requirement.data,
            water_frequency=form.water_frequency.data,
            difficulty_level=form.difficulty_level.data,
            maturity_height=form.maturity_height.data
        )
        
        db.session.add(product)
        db.session.commit()
        
        flash('Product created successfully!', 'success')
        return redirect(url_for('admin.products'))
    
    return render_template('admin/products/edit.html', form=form, product=None)

@admin_bp.route('/products/edit/<int:id>', methods=['GET', 'POST'])
@admin_required
def edit_product(id):
    product = Product.query.get_or_404(id)
    form = ProductForm(obj=product)
    form.category_id.choices = [(c.id, c.name) for c in Category.query.all()]
    
    if form.validate_on_submit():
        # Update product details
        product.name = form.name.data
        product.price = form.price.data
        product.stock = form.stock.data
        product.description = form.description.data
        product.care_instructions = form.care_instructions.data
        product.category_id = form.category_id.data
        product.is_featured = form.is_featured.data
        product.light_requirement = form.light_requirement.data
        product.water_frequency = form.water_frequency.data
        product.difficulty_level = form.difficulty_level.data
        product.maturity_height = form.maturity_height.data
        
        # Handle image upload if a new one is provided
        if form.image.data:
            filename = secure_filename(form.image.data.filename)
            upload_dir = os.path.join('static', 'uploads')
            if not os.path.exists(upload_dir):
                os.makedirs(upload_dir)
            image_path = os.path.join('uploads', filename)
            form.image.data.save(os.path.join('static', image_path))
            product.image = image_path
        
        db.session.commit()
        flash('Product updated successfully!', 'success')
        return redirect(url_for('admin.products'))
    
    return render_template('admin/products/edit.html', form=form, product=product)

@admin_bp.route('/products/delete/<int:id>', methods=['POST'])
@admin_required
def delete_product(id):
    product = Product.query.get_or_404(id)
    db.session.delete(product)
    db.session.commit()
    flash('Product deleted successfully!', 'success')
    return redirect(url_for('admin.products'))

# Categories
@admin_bp.route('/categories')
@admin_required
def categories():
    categories = Category.query.all()
    return render_template('admin/categories/index.html', categories=categories)

@admin_bp.route('/categories/create', methods=['GET', 'POST'])
@admin_required
def create_category():
    form = CategoryForm()
    
    if form.validate_on_submit():
        # Generate slug
        slug = slugify(form.name.data)
        
        # Check for existing slug
        existing_category = Category.query.filter_by(slug=slug).first()
        if existing_category:
            # Make slug unique
            count = 1
            new_slug = f"{slug}-{count}"
            while Category.query.filter_by(slug=new_slug).first():
                count += 1
                new_slug = f"{slug}-{count}"
            slug = new_slug
        
        category = Category(
            name=form.name.data,
            slug=slug,
            description=form.description.data
        )
        
        db.session.add(category)
        db.session.commit()
        
        flash('Category created successfully!', 'success')
        return redirect(url_for('admin.categories'))
    
    return render_template('admin/categories/edit.html', form=form, category=None)

@admin_bp.route('/categories/edit/<int:id>', methods=['GET', 'POST'])
@admin_required
def edit_category(id):
    category = Category.query.get_or_404(id)
    form = CategoryForm(obj=category)
    
    if form.validate_on_submit():
        category.name = form.name.data
        category.description = form.description.data
        
        db.session.commit()
        flash('Category updated successfully!', 'success')
        return redirect(url_for('admin.categories'))
    
    return render_template('admin/categories/edit.html', form=form, category=category)

@admin_bp.route('/categories/delete/<int:id>', methods=['POST'])
@admin_required
def delete_category(id):
    category = Category.query.get_or_404(id)
    
    # Check if category has products
    if len(category.products) > 0:
        flash('Cannot delete category. It has associated products.', 'danger')
        return redirect(url_for('admin.categories'))
    
    db.session.delete(category)
    db.session.commit()
    flash('Category deleted successfully!', 'success')
    return redirect(url_for('admin.categories'))

# Orders
@admin_bp.route('/orders')
@admin_required
def orders():
    orders = Order.query.order_by(Order.date_ordered.desc()).all()
    return render_template('admin/orders/index.html', orders=orders)

@admin_bp.route('/orders/<int:id>')
@admin_required
def order_detail(id):
    order = Order.query.get_or_404(id)
    form = OrderStatusForm(obj=order)
    return render_template('admin/orders/detail.html', order=order, form=form)

@admin_bp.route('/orders/<int:id>/update', methods=['POST'])
@admin_required
def update_order(id):
    order = Order.query.get_or_404(id)
    form = OrderStatusForm(request.form)
    
    if form.validate():
        order.status = form.status.data
        order.payment_status = form.payment_status.data
        order.tracking_number = form.tracking_number.data
        
        db.session.commit()
        flash('Order updated successfully!', 'success')
    
    return redirect(url_for('admin.order_detail', id=id))

# Users
@admin_bp.route('/users')
@admin_required
def users():
    users = User.query.all()
    return render_template('admin/users/index.html', users=users)

@admin_bp.route('/users/<int:id>/toggle-admin', methods=['POST'])
@admin_required
def toggle_admin(id):
    user = User.query.get_or_404(id)
    
    # Prevent removing admin from yourself
    if user.id == current_user.id:
        flash('You cannot remove your own admin privileges.', 'danger')
    else:
        user.is_admin = not user.is_admin
        db.session.commit()
        action = "granted" if user.is_admin else "removed"
        flash(f'Admin privileges {action} for {user.email}.', 'success')
    
    return redirect(url_for('admin.users'))
