from flask import Blueprint, session, redirect, url_for, render_template, request, flash, jsonify
from models.product import Product
from extensions import db, csrf
from flask_login import current_user
import json

cart_bp = Blueprint('cart', __name__)

def get_cart():
    """Get current cart from session"""
    if 'cart' not in session:
        session['cart'] = []
    return session['cart']

@cart_bp.route('/')
def view_cart():
    """View shopping cart"""
    cart = get_cart()
    cart_items = []
    total = 0
    
    for item in cart:
        product = Product.query.get(item['product_id'])
        if product:
            cart_item = {
                'id': product.id,
                'name': product.name,
                'slug': product.slug,
                'price': product.price,
                'quantity': item['quantity'],
                'stock': product.stock,
                'image': product.image,
                'subtotal': product.price * item['quantity']
            }
            cart_items.append(cart_item)
            total += cart_item['subtotal']
    
    # Handle JSON format for AJAX requests
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return jsonify({'items': cart_items, 'total': total})
    
    return render_template('cart/cart.html', cart_items=cart_items, total=total)

@cart_bp.route('/add', methods=['POST'])
def add_to_cart():
    """Add product to cart"""
    product_id = int(request.form.get('product_id'))
    quantity = int(request.form.get('quantity', 1))
    
    # Validate product exists and is in stock
    product = Product.query.get_or_404(product_id)
    if product.stock < quantity:
        flash(f'Sorry, only {product.stock} items available.', 'danger')
        return redirect(request.referrer)
    
    cart = get_cart()
    
    # Check if product already in cart
    for item in cart:
        if item['product_id'] == product_id:
            new_quantity = item['quantity'] + quantity
            if new_quantity > product.stock:
                flash(f'Cannot add more. Stock limit reached.', 'warning')
                new_quantity = product.stock
            item['quantity'] = new_quantity
            session.modified = True
            
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return jsonify({
                    'success': True, 
                    'message': f'Added {quantity} more to cart',
                    'cart_count': sum(item['quantity'] for item in cart)
                })
            
            flash(f'Updated quantity in your cart.', 'success')
            return redirect(url_for('cart.view_cart'))
    
    # Add new item to cart
    cart.append({
        'product_id': product_id,
        'quantity': quantity
    })
    session.modified = True
    
    # Handle AJAX request
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return jsonify({
            'success': True, 
            'message': 'Item added to cart',
            'cart_count': sum(item['quantity'] for item in cart)
        })
    
    flash('Item added to your cart!', 'success')
    return redirect(url_for('cart.view_cart'))

@cart_bp.route('/remove/<int:product_id>', methods=['POST'])
def remove_from_cart(product_id):
    """Remove product from cart"""
    cart = get_cart()
    for i, item in enumerate(cart):
        if item['product_id'] == product_id:
            cart.pop(i)
            session.modified = True
            break
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return jsonify({'success': True})
    
    flash('Item removed from cart.', 'success')
    return redirect(url_for('cart.view_cart'))

@cart_bp.route('/update/<int:product_id>', methods=['POST'])
def update_cart_item(product_id):
    """Update product quantity in cart"""
    action = request.form.get('action')
    cart = get_cart()
    
    # Find the item in the cart
    for item in cart:
        if item['product_id'] == product_id:
            product = Product.query.get(product_id)
            if not product:
                flash('Product no longer available.', 'danger')
                return redirect(url_for('cart.view_cart'))
            
            if action == 'increase':
                if item['quantity'] < product.stock:
                    item['quantity'] += 1
                else:
                    flash('Maximum stock reached.', 'warning')
            elif action == 'decrease':
                if item['quantity'] > 1:
                    item['quantity'] -= 1
            
            session.modified = True
            break
    
    return redirect(url_for('cart.view_cart'))

@cart_bp.route('/clear', methods=['POST'])
def clear_cart():
    """Clear the entire cart"""
    session['cart'] = []
    flash('Your cart has been cleared.', 'success')
    return redirect(url_for('cart.view_cart'))

@cart_bp.context_processor
def cart_context_processor():
    """Add cart information to all templates"""
    cart = get_cart()
    item_count = sum(item['quantity'] for item in cart)
    return {'cart_count': item_count}
