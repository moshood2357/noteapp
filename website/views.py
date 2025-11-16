
from flask import Blueprint, render_template,request, flash,jsonify, redirect,url_for

from flask_login import current_user, login_required
from .form import RegistrationForm, LoginForm
from .models import Note
from . import db
import json

views = Blueprint('views', __name__)

@views.route('/', methods=(['GET', 'POST']))
@login_required
def home():
    if request.method == 'POST':
        note = request.form.get('note')

        if len(note) < 1:
            flash('Note is too short. Make sure to add a note', category = 'error')
        else:
            new_note = Note(data=note, user_id=current_user.id)
            db.session.add(new_note)
            db.session.commit()
            flash('Note added successfully', category='success')
    return render_template("home.html", user=current_user)


@views.route('/delete-note/', methods=['POST'])
def delete_note():
    note = json.loads(request.data)
    noteId = note['noteId']
    note = Note.query.get(noteId)

    if note:
        if note.user_id == current_user.id:
            db.session.delete(note)
            db.session.commit()
    return jsonify({})  



@views.route("/register/", methods=['GET', 'POST'])
def Sign_up():
    form = RegistrationForm()
    if form.validate_on_submit():
         flash(f'Account created for {form.name.data}!', category = 'success')
         return redirect(url_for('views.index'))

    return render_template('started.html',form=form)


@views.route("/sign-in/", methods=['GET', 'POST'])
def Sign_in():
    
    form = LoginForm()
    if form.validate_on_submit():
        flash(f'{form.email.data}! successfully logged in', category = 'success')
        return redirect(url_for('views.index'))

    return render_template('go_in.html',form=form)

@views.route("/index/")
def index():
    return render_template('index.html')