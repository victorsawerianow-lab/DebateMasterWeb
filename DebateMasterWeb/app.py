from flask import Flask, render_template
from extensions import db
import os


def create_app():
    app = Flask(__name__)
    
    # Configuration
    app.config['SECRET_KEY'] = 'dev-secret-key' # Change in production
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///debate_master.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    db.init_app(app)

    # Register Blueprints
    from active_mode.routes import active_bp
    from analytics.routes import analytics_bp
    app.register_blueprint(active_bp)
    app.register_blueprint(analytics_bp)

    @app.route('/')
    def index():
        return render_template('index.html')

    return app

if __name__ == '__main__':
    app = create_app()
    with app.app_context():
        db.create_all()
    app.run(debug=True)
