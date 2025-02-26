from extensions import db
from datetime import datetime

class Address(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    street = db.Column(db.String(200), nullable=False)
    city = db.Column(db.String(100), nullable=False)
    state = db.Column(db.String(100), nullable=True)
    postal_code = db.Column(db.String(20), nullable=False)
    country = db.Column(db.String(2), nullable=False)
    is_default = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<Address {self.id}: {self.street}, {self.city}>'
    
    @property
    def formatted_address(self):
        """Return a nicely formatted address string"""
        address_parts = [self.street, self.city]
        if self.state:
            address_parts.append(self.state)
        address_parts.append(self.postal_code)
        address_parts.append(self.get_country_name())
        
        return f"{self.name}, {', '.join(address_parts)}"
    
    def get_country_name(self):
        """Return the full country name for the country code"""
        countries = {
            'US': 'United States',
            'CA': 'Canada',
            'MX': 'Mexico',
            'GB': 'United Kingdom',
            'AU': 'Australia',
            'FR': 'France',
            'DE': 'Germany',
            'JP': 'Japan'
        }
        return countries.get(self.country, self.country)
