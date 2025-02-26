from flask import Blueprint, render_template, redirect, url_for, flash, session, request
from flask_login import login_required, current_user
from models.order import Order, OrderItem, OrderStatus
from models.product import Product
from models.address import Address
from forms.order_forms import ShippingAddressForm
from extensions import db
from datetime import datetime

orders_bp = Blueprint('orders', __name__)

def get_cart_items():
    """Get cart items with product details"""
    if 'cart' not in session or not session['cart']:
        return [], 0
    
    cart_items = []
    total = 0
    
    for item in session['cart']:
        product = Product.query.get(item['product_id'])
        if product:
            cart_item = {
                'id': product.id,
                'name': product.name,
                'price': product.price,
                'quantity': item['quantity'],
                'subtotal': product.price * item['quantity']
            }
            cart_items.append(cart_item)
            total += cart_item['subtotal']
    
    return cart_items, total

@orders_bp.route('/checkout', methods=['GET', 'POST'])
@login_required
def checkout():
    """Checkout process"""
    # Get cart items
    cart_items, subtotal = get_cart_items()
    
    if not cart_items:
        flash('Your cart is empty. Add some products before checking out.', 'warning')
        return redirect(url_for('products.index'))
    
    # Check stock availability
    for item in cart_items:
        product = Product.query.get(item['id'])
        if product.stock < item['quantity']:
            flash(f'Sorry, only {product.stock} units of {product.name} are available.', 'danger')
            return redirect(url_for('cart.view_cart'))
    
    # Calculate totals
    shipping = 0 if subtotal >= 50 else 5.99
    total = subtotal + shipping
    
    # Get user's addresses
    addresses = Address.query.filter_by(user_id=current_user.id).all()
    
    # Create form and populate address choices
    form = ShippingAddressForm()
    
    # Set address choices for the SelectField
    address_choices = [(address.id, address.formatted_address) for address in addresses]
    form.address_id.choices = address_choices if address_choices else [(-1, 'No addresses available')]
    
    # Default to first address if available
    if addresses and not form.is_submitted():
        default_address = next((addr for addr in addresses if addr.is_default), addresses[0])
        form.use_existing_address.data = True
        form.address_id.data = default_address.id
    
    if form.validate_on_submit():
        # Get or create shipping address
        if form.use_existing_address.data and form.address_id.data and form.address_id.data != -1:
            shipping_address = Address.query.get(form.address_id.data)
            if shipping_address.user_id != current_user.id:
                flash('Invalid address selection.', 'danger')
                return redirect(url_for('orders.checkout'))
        else:
            # Create new address
            shipping_address = Address(
                user_id=current_user.id,
                name=form.name.data,
                street=form.street.data,
                city=form.city.data,
                state=form.state.data,
                postal_code=form.postal_code.data,
                country=form.country.data,
                is_default=form.set_default.data
            )
            db.session.add(shipping_address)
            db.session.flush()  # Get the ID without committing
        
        # Create order
        order = Order(
            user_id=current_user.id,
            shipping_address_id=shipping_address.id,
            billing_address_id=shipping_address.id,  # Using same address for billing
            total_price=total,
            status=OrderStatus.PENDING.value,
            payment_method=form.payment_method.data,
            payment_status="pending",
            notes=form.notes.data
        )
        db.session.add(order)
        db.session.flush()
        
        # Add order items
        for item in cart_items:
            product = Product.query.get(item['id'])
            order_item = OrderItem(
                order_id=order.id,
                product_id=product.id,
                quantity=item['quantity'],
                price=product.price
            )
            db.session.add(order_item)
            
            # Update product stock
            product.stock -= item['quantity']
        
        # Commit all changes
        db.session.commit()
        
        # Clear cart
        session['cart'] = []
        
        flash('Your order has been placed successfully!', 'success')
        return redirect(url_for('orders.confirmation', order_id=order.id))
    
    return render_template(
        'orders/checkout.html',
        form=form,
        cart_items=cart_items,
        subtotal=subtotal,
        shipping=shipping,
        total=total,
        addresses=addresses
    )

@orders_bp.route('/confirmation/<int:order_id>')
@login_required
def confirmation(order_id):
    """Order confirmation page"""
    order = Order.query.filter_by(id=order_id, user_id=current_user.id).first_or_404()
    return render_template('orders/confirmation.html', order=order)

@orders_bp.route('/')
@login_required
def index():
    """View user orders"""
    orders = Order.query.filter_by(user_id=current_user.id).order_by(Order.date_ordered.desc()).all()
    return render_template('orders/index.html', orders=orders)

@orders_bp.route('/<int:order_id>')
@login_required
def detail(order_id):
    """View order details"""
    order = Order.query.filter_by(id=order_id, user_id=current_user.id).first_or_404()
    return render_template('orders/detail.html', order=order)

@orders_bp.route('/<int:order_id>/cancel', methods=['POST'])
@login_required
def cancel_order(order_id):
    """Cancel an order"""
    order = Order.query.filter_by(id=order_id, user_id=current_user.id).first_or_404()
    
    if order.is_cancelable:
        # Restore stock
        for item in order.items:
            product = item.product
            if product:
                product.stock += item.quantity
        
        order.status = OrderStatus.CANCELED.value
        db.session.commit()
        flash('Your order has been canceled.', 'success')
    else:
        flash('This order cannot be canceled.', 'danger')
    
    return redirect(url_for('orders.detail', order_id=order.id))
