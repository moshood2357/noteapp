from flask import Blueprint, render_template, redirect, url_for, request, flash
from .models import User
from . import db
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import logout_user, current_user, login_required, login_user

from flask_mail import Message
from . import mail

auth = Blueprint('auth', __name__)

@auth.route('/login/', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password =request.form.get('password')
        remember = True if request.form.get('remember') else False

        user = User.query.filter_by(email=email).first()
        if user:
            if check_password_hash(user.password, password):
                login_user(user, remember=remember)
                flash('logged in successfully', category = 'success')
                return redirect(url_for('views.home'))
            else:
                flash('Incorrect Password, please try again', category ='error')
        else:
            flash('Email  does not exist. Check the email and try again', category = 'error')
    return render_template("login.html", user=current_user)

@auth.route('/logout/')
@login_required 
def logout():
    logout_user()
    return redirect(url_for('auth.login'))

@auth.route('/sign-up/', methods=['GET','POST'])
def sign_up():
    if request.method == 'POST':
        email =  request.form.get('email')
        first_name =  request.form.get('firstName')
        password1 =  request.form.get('password1')
        password2 =  request.form.get('password2')

        user = User.query.filter_by(email=email).first()
        if user:
            flash('Email already exist', category = 'error')
        elif len(email) < 4:
            flash('Email must be greater than 4 characters.', category = 'error')
        elif len(first_name) < 2:
            flash('Firstname must be greater than 1 characters', category = 'error')
        elif password1 != password2:
            flash('Passwords Don\'t match', category = 'error')
        elif len(password1) < 7:
            flash('Password must be at least 7 characters', category = 'error')
       
        else:
           new_user = User(email=email, fist_name=first_name, password=generate_password_hash(password1, method='pbkdf2:sha256'))
           db.session.add(new_user)
           db.session.commit()
           login_user(new_user, remember=True)
           flash('Account created!', category = 'success')
           return redirect(url_for('views.home'))
            
    return render_template("sign_up.html", user=current_user) 




@auth.route('/forgot-password/', methods=['GET', 'POST'])
def forgot_password():
    if request.method == 'POST':
        email = request.form.get('email')
        user = User.query.filter_by(email=email).first()

        if user:
            token = user.get_reset_token()
            reset_url = url_for('auth.reset_token', token=token, _external=True)

            msg = Message('Password Reset Request',
                          sender='youremail@gmail.com',
                          recipients=[user.email])
            msg.body = f'''To reset your password, visit the following link:
{reset_url}

If you didn’t request this, simply ignore this email.
'''
            mail.send(msg)
            flash('A password reset email has been sent.', category='success')
            return redirect(url_for('auth.login'))
        else:
            flash('Email address not found.', category='error')

    return render_template('forgot_password.html', user=current_user)


@auth.route('/reset-password/<token>', methods=['GET', 'POST'])
def reset_token(token):
    user = User.verify_reset_token(token)
    if not user:
        flash('That link is invalid or expired.', category='error')
        return redirect(url_for('auth.forgot_password'))

    if request.method == 'POST':
        password1 = request.form.get('password1')
        password2 = request.form.get('password2')

        if password1 != password2:
            flash('Passwords do not match.', category='error')
        else:
            user.password = generate_password_hash(password1, method='pbkdf2:sha256')
            db.session.commit()
            flash('Your password has been updated! You can now log in.', category='success')
            return redirect(url_for('auth.login'))

    return render_template('reset_password.html')
