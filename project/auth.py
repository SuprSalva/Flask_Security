from flask import Blueprint, render_template, redirect, url_for, request, flash, current_app
from werkzeug.security import generate_password_hash, check_password_hash
from flask_security import login_required
from flask_security.utils import login_user, logout_user
from .models import User
from . import db

auth = Blueprint('auth', __name__, url_prefix='/security')

@auth.route('/login')
def login():
    return render_template('/security/login.html')
@auth.route('/login', methods=['POST'])
def login_post():
    email = request.form.get('email')
    password = request.form.get('password')
    remember = True if request.form.get('remember') else False

    user = User.query.filter_by(email=email).first()

    if not user or not check_password_hash(user.password, password):
        import logging
        logging.warning(f"Intento fallido de login con email: {email}")
        flash("El usuario y/o la contraseña son incorrectos")
        return redirect(url_for('auth.login'))
    
    login_user(user, remember=remember)
    import logging
    logging.info(f"Login exitoso: {user.email}")
    return redirect(url_for("main.profile"))

@auth.route("/register")
def register():
    return render_template('/security/register.html')

@auth.route('/register', methods=['POST'])
def register_post():
    email = request.form.get('email')
    name = request.form.get('name')
    password = request.form.get('password')

    user = User.query.filter_by(email=email).first()
    

    if user:
        flash("El correo electrónico ya existe")
        
        return redirect(url_for('auth.register'))

    
    from . import user_datastore 
    
    hashed_password = generate_password_hash(password, method='pbkdf2:sha256')
    user_datastore.create_user(
        name=name,
        email=email, 
        password=hashed_password)
    
    user = user_datastore.find_user(email=email)
    
    user_datastore.add_role_to_user(user, 'end-user')

    db.session.commit()
    import logging  
    logging.info(f"Nuevo usuario registrado: {email}")
    return redirect(url_for('auth.login'))

@auth.route('/logout')
def logout():
    import logging
    logging.info("Usuario cerro sesion")
    logout_user()
    return redirect(url_for('main.index'))