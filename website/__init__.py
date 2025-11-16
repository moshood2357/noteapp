from flask import Flask
from flask_sqlalchemy import SQLAlchemy
import os
from flask_login import LoginManager
from datetime import timedelta
from dotenv import load_dotenv
from flask_mail import Mail



db = SQLAlchemy()
mail = Mail()
DB_NAME = "database.db"


def create_app():
    load_dotenv()

    app = Flask(__name__)
    
    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY')

    db_path = os.path.join(app.instance_path, os.getenv('DB_NAME', 'database.db'))
    app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{db_path}"

    # app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL')
    app.config['REMEMBER_COOKIE_DURATION'] = timedelta(days=int(os.getenv('REMEMBER_COOKIE_DURATION_DAYS', 90)))

    # Mail settings
    app.config['MAIL_SERVER'] = os.getenv('MAIL_SERVER')
    app.config['MAIL_PORT'] = int(os.getenv('MAIL_PORT', 587))
    app.config['MAIL_USE_TLS'] = os.getenv('MAIL_USE_TLS') == 'True'
    app.config['MAIL_USERNAME'] = os.getenv('MAIL_USERNAME')
    app.config['MAIL_PASSWORD'] = os.getenv('MAIL_PASSWORD')
    app.config['MAIL_DEFAULT_SENDER'] = os.getenv('MAIL_DEFAULT_SENDER')
    db.init_app(app)
    # app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:MyPassword123@localhost/flaskdb'
    # app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    from .views import views
    from .auth import  auth

    app.register_blueprint(views, url_prefix='/')
    app.register_blueprint(auth, url_prefix='/')

    from .models import User, Note

    # db.init_app(app)
    create_database(app)


    login_manager = LoginManager()
    login_manager.login_view = 'auth.login'
    login_manager.init_app(app)
    
    @login_manager.user_loader
    def load_user(id):
        return User.query.get(int(id))


    return app

# def create_database(app):
#     with app.app_context():
#         db.create_all()
#         db_path = os.path.join(os.getcwd(), DB_NAME)
#         print(f"✅ Created Database at: {db_path}")
#         print('Created Database!')

def create_database(app):
    with app.app_context():
        db_path = os.path.join(app.instance_path, DB_NAME)
        os.makedirs(app.instance_path, exist_ok=True)  # ensure instance folder exists

        if not os.path.exists(db_path):
            db.create_all()
            print(f"✅ Created Database at: {db_path}")
        else:
            print(f"ℹ️ Database already exists at: {db_path}")
