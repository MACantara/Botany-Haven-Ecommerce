from extensions import db
from datetime import datetime
from enum import Enum

class OrderStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    SHIPPED = "shipped"
    DELIVERED = "delivered"
    CANCELED = "canceled"
    REFUNDED = "refunded"

class PaymentMethod(str, Enum):
    CREDIT_CARD = "credit_card"
    PAYPAL = "paypal"
    BANK_TRANSFER = "bank_transfer"
    CASH_ON_DELIVERY = "cash_on_delivery"

class Order(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    date_ordered = db.Column(db.DateTime, default=datetime.utcnow)
    total_price = db.Column(db.Float, nullable=False)
    shipping_address_id = db.Column(db.Integer, db.ForeignKey('address.id'), nullable=True)
    billing_address_id = db.Column(db.Integer, db.ForeignKey('address.id'), nullable=True)
    status = db.Column(db.String(20), default=OrderStatus.PENDING.value)
    tracking_number = db.Column(db.String(50), nullable=True)
    payment_method = db.Column(db.String(20), nullable=True)
    payment_status = db.Column(db.String(20), default="pending")
    notes = db.Column(db.Text, nullable=True)
    
    # Relationships
    items = db.relationship('OrderItem', backref='order', lazy=True, cascade='all, delete-orphan')
    shipping_address = db.relationship('Address', foreign_keys=[shipping_address_id])
    billing_address = db.relationship('Address', foreign_keys=[billing_address_id])
    
    def __repr__(self):
        return f'<Order {self.id}>'
    
    @property
    def item_count(self):
        """Calculate total number of items in order"""
        return sum(item.quantity for item in self.items)
    
    @property
    def formatted_date(self):
        """Return formatted date string"""
        return self.date_ordered.strftime('%B %d, %Y')
    
    @property
    def is_cancelable(self):
        """Determine if order can be canceled"""
        cancelable_statuses = [OrderStatus.PENDING.value, OrderStatus.PROCESSING.value]
        return self.status in cancelable_statuses

class OrderItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey('order.id'), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey('product.id'), nullable=False)
    quantity = db.Column(db.Integer, default=1)
    price = db.Column(db.Float, nullable=False)  # Price at time of purchase
    
    # Updated relationship definition to match Product side
    product = db.relationship('Product', back_populates='order_items')
    
    def __repr__(self):
        return f'<OrderItem {self.id}>'
    
    @property
    def subtotal(self):
        """Calculate subtotal for this item"""
        return self.price * self.quantity
