from flask import Blueprint, render_template, redirect, url_for, flash, request, abort
from flask_login import login_user, logout_user, current_user, login_required
from forms.auth_forms import RegistrationForm, LoginForm
from forms.reset_password_form import ResetPasswordRequestForm, ResetPasswordForm
from forms.profile_forms import ProfileForm, ChangePasswordForm, AddressForm
from models.user import User
from models.address import Address
from extensions import db
from utils.email import send_password_reset_email
import secrets
import datetime

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    """Handle user registration"""
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))
        
    form = RegistrationForm()
    
    if form.validate_on_submit():
        user = User(
            email=form.email.data,
            first_name=form.first_name.data,
            last_name=form.last_name.data
        )
        user.set_password(form.password.data)
        
        db.session.add(user)
        db.session.commit()
        
        flash('Your account has been created! You can now log in.', 'success')
        return redirect(url_for('auth.login'))
        
    return render_template('auth/register.html', form=form)

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """Handle user login"""
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))
        
    form = LoginForm()
    
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        
        if user and user.check_password(form.password.data):
            login_user(user, remember=form.remember.data)  # Changed from form.remember_me.data to form.remember.data
            next_page = request.args.get('next')
            flash('Login successful!', 'success')
            return redirect(next_page or url_for('main.index'))
        else:
            flash('Login unsuccessful. Please check your email and password.', 'danger')
            
    return render_template('auth/login.html', form=form)

@auth_bp.route('/logout')
@login_required
def logout():
    """Handle user logout"""
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('main.index'))

@auth_bp.route('/profile')
@login_required
def profile():
    """Show personal information page"""
    form = ProfileForm(obj=current_user)
    return render_template('auth/profile/personal.html', form=form, active_tab='personal')

@auth_bp.route('/profile/addresses')
@login_required
def addresses():
    """View and manage user addresses"""
    addresses = Address.query.filter_by(user_id=current_user.id).all()
    form = AddressForm()
    return render_template('auth/profile/addresses.html', addresses=addresses, form=form, active_tab='addresses')

@auth_bp.route('/profile/password')
@login_required
def change_password_page():
    """Show change password page"""
    form = ChangePasswordForm()
    return render_template('auth/profile/password.html', form=form, active_tab='password')

@auth_bp.route('/profile/addresses/add', methods=['GET', 'POST'])
@login_required
def add_address():
    """Add a new address to user's profile or edit existing one"""
    form = AddressForm()
    
    if form.validate_on_submit():
        address_id = request.form.get('address_id', None)
        
        # Using session.no_autoflush to prevent premature autoflush
        with db.session.no_autoflush:
            if address_id:
                # Update existing address
                address = Address.query.get(address_id)
                if address and address.user_id == current_user.id:
                    address.name = form.name.data
                    address.street = form.street.data
                    address.city = form.city.data
                    address.state = form.state.data
                    address.postal_code = form.postal_code.data
                    address.country = form.country.data
                    
                    # If this address is being set as default, unset others
                    if form.is_default.data and not address.is_default:
                        Address.query.filter_by(
                            user_id=current_user.id, is_default=True
                        ).update({'is_default': False})
                    
                    address.is_default = form.is_default.data
                    flash('Address updated successfully!', 'success')
                else:
                    flash('Invalid address selection.', 'danger')
                    return redirect(url_for('auth.addresses'))
            else:
                # Create new address
                # If this is the first address, make it default
                is_default = form.is_default.data
                if not Address.query.filter_by(user_id=current_user.id).first():
                    is_default = True
                elif is_default:
                    # If setting as default, unset current default
                    Address.query.filter_by(
                        user_id=current_user.id, is_default=True
                    ).update({'is_default': False})
                
                # Make sure required fields are provided
                if not form.name.data or not form.street.data:
                    if not form.name.data:
                        form.name.errors.append("Name is required")
                    if not form.street.data:
                        form.street.errors.append("Street address is required")
                    return render_template('auth/profile/addresses.html', form=form)
                
                address = Address(
                    user_id=current_user.id,
                    name=form.name.data,
                    street=form.street.data,
                    city=form.city.data,
                    state=form.state.data,
                    postal_code=form.postal_code.data,
                    country=form.country.data,
                    is_default=is_default
                )
                db.session.add(address)
                flash('Address added successfully!', 'success')
            
            db.session.commit()
        
        return redirect(url_for('auth.addresses'))
    
    return render_template('auth/profile/addresses.html', form=form)

@auth_bp.route('/profile/addresses/<int:address_id>/delete', methods=['POST'])
@login_required
def delete_address(address_id):
    """Delete an address"""
    address = Address.query.filter_by(id=address_id, user_id=current_user.id).first_or_404()
    
    # If this is a default address and there are other addresses, set another as default
    if address.is_default:
        other_address = Address.query.filter(
            Address.user_id == current_user.id, 
            Address.id != address_id
        ).first()
        
        if other_address:
            other_address.is_default = True
    
    db.session.delete(address)
    db.session.commit()
    
    flash('Address deleted successfully.', 'success')
    return redirect(url_for('auth.addresses'))

@auth_bp.route('/change-password', methods=['POST'])
@login_required
def change_password():
    """Handle password changes"""
    form = ChangePasswordForm()
    
    if form.validate_on_submit():
        if current_user.check_password(form.current_password.data):
            current_user.set_password(form.new_password.data)
            db.session.commit()
            flash('Your password has been updated.', 'success')
        else:
            flash('Current password is incorrect.', 'error')
    
    return redirect(url_for('auth.profile'))

@auth_bp.route('/reset-password-request', methods=['GET', 'POST'])
def reset_password_request():
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))
    
    form = ResetPasswordRequestForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        if user:
            # Generate reset token
            token = secrets.token_urlsafe(32)
            user.reset_token = token
            user.reset_token_expiry = datetime.datetime.now() + datetime.timedelta(hours=24)
            db.session.commit()
            
            # Send email with reset link
            send_password_reset_email(user)
            
            flash('Check your email for instructions to reset your password.', 'success')
            return redirect(url_for('auth.login'))
        else:
            # Still show success message to prevent email enumeration
            flash('Check your email for instructions to reset your password.', 'success')
            return redirect(url_for('auth.login'))
    
    return render_template('auth/reset_password_request.html', form=form)


@auth_bp.route('/reset-password/<token>', methods=['GET', 'POST'])
def reset_password(token):
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))
    
    # Find user with this token
    user = User.query.filter_by(reset_token=token).first()
    
    # Check if token is valid and not expired
    if not user or not user.reset_token_expiry or user.reset_token_expiry < datetime.datetime.now():
        flash('The password reset link is invalid or has expired.', 'error')
        return redirect(url_for('auth.reset_password_request'))
    
    form = ResetPasswordForm()
    if form.validate_on_submit():
        user.set_password(form.password.data)
        # Clear the reset token fields
        user.reset_token = None
        user.reset_token_expiry = None
        db.session.commit()
        flash('Your password has been reset successfully.', 'success')
        return redirect(url_for('auth.login'))
    
    return render_template('auth/reset_password.html', form=form)
