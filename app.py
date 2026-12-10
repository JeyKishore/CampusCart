from flask import Flask, render_template
from config import Config
from extensions import db
from routes.dashboard import dashboard
from routes.profile import profile
from routes.products import products
from routes.cart import cart
from routes.checkout import checkout
from routes.admin import admin
from routes.orders import orders

from models import User, Profile, Category, Product, Cart
from routes.auth import auth

app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)

# Register Blueprint
app.register_blueprint(auth)
app.register_blueprint(dashboard)
app.register_blueprint(profile)
app.register_blueprint(products)
app.register_blueprint(cart)
app.register_blueprint(checkout)
app.register_blueprint(admin)
app.register_blueprint(orders)


@app.route("/")
def landing():
    return render_template("index.html")


with app.app_context():

    db.create_all()

    categories = [
        "Books",
        "Electronics",
        "Stationery",
        "Accessories",
        "Clothing",
        "Others"
    ]

    for name in categories:
        existing = Category.query.filter_by(name=name).first()

        if not existing:
            db.session.add(Category(name=name))

    db.session.commit()


if __name__ == "__main__":
    app.run(debug=True)