import click
from flask.cli import with_appcontext
from models.user import User
from extensions import db

@click.command('create-admin')
@click.argument('email')
@click.argument('password')
@click.argument('first_name')
@click.argument('last_name')
@with_appcontext
def create_admin(email, password, first_name, last_name):
    """Create an admin user."""
    if User.query.filter_by(email=email).first():
        click.echo(f"User with email {email} already exists")
        return
    
    admin = User(
        email=email,
        first_name=first_name,
        last_name=last_name,
        is_admin=True
    )
    admin.set_password(password)  # Using the set_password method
    db.session.add(admin)
    db.session.commit()
    click.echo(f"Admin user {email} created successfully")
