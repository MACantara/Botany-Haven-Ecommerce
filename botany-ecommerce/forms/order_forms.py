from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SelectField, BooleanField, RadioField, IntegerField, HiddenField
from wtforms.validators import DataRequired, Length, Email, Optional
from models.order import PaymentMethod

class ShippingAddressForm(FlaskForm):
    """Form for shipping address during checkout"""
    # Address selection
    use_existing_address = BooleanField('Use existing address')
    address_id = SelectField('Select Address', coerce=int, validators=[Optional()])
    
    # New address fields
    name = StringField('Full Name', validators=[Optional(), Length(max=100)])
    street = StringField('Street Address', validators=[Optional(), Length(max=200)])
    city = StringField('City', validators=[Optional(), Length(max=100)])
    state = StringField('State/Province', validators=[Optional(), Length(max=100)])
    postal_code = StringField('Postal Code', validators=[Optional(), Length(max=20)])
    country = SelectField('Country', validators=[Optional()], choices=[
        ('US', 'United States'),
        ('CA', 'Canada'),
        ('MX', 'Mexico'),
        ('GB', 'United Kingdom'),
        ('AU', 'Australia'),
        ('FR', 'France'),
        ('DE', 'Germany'),
        ('JP', 'Japan')
    ])
    set_default = BooleanField('Set as default address')
    
    # Payment information
    payment_method = SelectField('Payment Method', validators=[DataRequired()],
                                choices=[
                                    (PaymentMethod.CREDIT_CARD.value, 'Credit Card'),
                                    (PaymentMethod.PAYPAL.value, 'PayPal'),
                                    (PaymentMethod.BANK_TRANSFER.value, 'Bank Transfer'),
                                    (PaymentMethod.CASH_ON_DELIVERY.value, 'Cash on Delivery')
                                ])
    
    # Order notes
    notes = TextAreaField('Order Notes', validators=[Optional(), Length(max=500)])
    
    # Fixed validate method with correct signature
    def validate(self, extra_validators=None):
        """Custom validation to ensure we have full address info"""
        if not super().validate(extra_validators=extra_validators):
            return False
        
        # If using existing address, validate address_id is provided
        if self.use_existing_address.data:
            if not self.address_id.data:
                self.address_id.errors.append("Please select an address.")
                return False
            return True
        
        # Otherwise validate new address fields
        required_fields = [
            (self.name, "Please enter your full name."),
            (self.street, "Please enter your street address."),
            (self.city, "Please enter your city."),
            (self.postal_code, "Please enter your postal code."),
            (self.country, "Please select your country.")
        ]
        
        valid = True
        for field, message in required_fields:
            if not field.data:
                field.errors.append(message)
                valid = False
        
        return valid

class ReviewOrderForm(FlaskForm):
    """Form for final review of order"""
    agree_to_terms = BooleanField('I agree to the terms and conditions', validators=[DataRequired()])
    
class CancelOrderForm(FlaskForm):
    """Form for canceling an order"""
    reason = SelectField('Reason for Cancellation', validators=[DataRequired()],
                        choices=[
                            ('changed_mind', 'Changed my mind'),
                            ('found_better_price', 'Found a better price elsewhere'),
                            ('ordered_by_mistake', 'Ordered by mistake'),
                            ('shipping_too_slow', 'Shipping will take too long'),
                            ('other', 'Other reason')
                        ])
    additional_info = TextAreaField('Additional Information', validators=[Optional(), Length(max=500)])
