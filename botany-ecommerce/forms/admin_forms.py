from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed
from wtforms import StringField, FloatField, IntegerField, TextAreaField, BooleanField, SelectField, SubmitField
from wtforms.validators import DataRequired, Length, NumberRange, Optional
from models.order import OrderStatus

class ProductForm(FlaskForm):
    name = StringField('Product Name', validators=[DataRequired(), Length(max=100)])
    price = FloatField('Price', validators=[DataRequired(), NumberRange(min=0)])
    stock = IntegerField('Stock Quantity', validators=[DataRequired(), NumberRange(min=0)])
    description = TextAreaField('Description', validators=[Optional()])
    care_instructions = TextAreaField('Care Instructions', validators=[Optional()])
    category_id = SelectField('Category', coerce=int, validators=[DataRequired()])
    image = FileField('Product Image', validators=[
        FileAllowed(['jpg', 'jpeg', 'png', 'gif'], 'Images only!')
    ])
    is_featured = BooleanField('Feature on Homepage', default=False)
    
    # Plant-specific fields
    light_requirement = SelectField('Light Requirement', choices=[
        ('', 'Select Light Requirement'),
        ('low', 'Low Light'),
        ('medium', 'Medium Light'),
        ('bright', 'Bright Indirect Light'),
        ('direct', 'Direct Sunlight')
    ], validators=[Optional()])
    
    water_frequency = SelectField('Water Frequency', choices=[
        ('', 'Select Water Frequency'),
        ('low', 'Every 2-3 weeks'),
        ('medium', 'Weekly'),
        ('high', '2-3 times per week')
    ], validators=[Optional()])
    
    difficulty_level = SelectField('Difficulty Level', choices=[
        ('', 'Select Difficulty Level'),
        ('beginner', 'Beginner Friendly'),
        ('intermediate', 'Intermediate Care'),
        ('expert', 'Expert Care Required')
    ], validators=[Optional()])
    
    maturity_height = StringField('Maturity Height', validators=[Optional(), Length(max=50)])
    
    submit = SubmitField('Save Product')

class CategoryForm(FlaskForm):
    name = StringField('Category Name', validators=[DataRequired(), Length(max=80)])
    description = TextAreaField('Description', validators=[Optional()])
    submit = SubmitField('Save Category')

class OrderStatusForm(FlaskForm):
    status = SelectField('Order Status', choices=[
        (OrderStatus.PENDING.value, 'Pending'),
        (OrderStatus.PROCESSING.value, 'Processing'),
        (OrderStatus.SHIPPED.value, 'Shipped'),
        (OrderStatus.DELIVERED.value, 'Delivered'),
        (OrderStatus.CANCELED.value, 'Canceled'),
        (OrderStatus.REFUNDED.value, 'Refunded')
    ], validators=[DataRequired()])
    
    payment_status = SelectField('Payment Status', choices=[
        ('pending', 'Pending'),
        ('paid', 'Paid'),
        ('failed', 'Failed'),
        ('refunded', 'Refunded')
    ], validators=[DataRequired()])
    
    tracking_number = StringField('Tracking Number', validators=[Optional(), Length(max=50)])
    
    submit = SubmitField('Update Order')
