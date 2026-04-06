from flask import Flask, render_template, request, redirect, session
from flask_sqlalchemy import SQLAlchemy
from flask import flash 

app = Flask(__name__)

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SECRET_KEY'] = 'secret123'

db = SQLAlchemy(app)

# ---------------- MODELS ----------------

class Visitor(db.Model):
    id = db.Column(db.Integer, primary_key=True)

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100))
    password = db.Column(db.String(100))

class Cake(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    price = db.Column(db.Integer)
    image = db.Column(db.String(100))   # ✅ important

    
    # Order Table ⭐
class Order(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    cake_name = db.Column(db.String(100))
    price = db.Column(db.Integer)
    quantity = db.Column(db.Integer, default=1)   # ✅ ADD THIS

# ---------------- ROUTES ----------------



@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        user = User(username=username, password=password)
        db.session.add(user)
        db.session.commit()

        return redirect('/login')

    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        # no validation needed
        session['user'] = request.form['username']
        return redirect('/')   # 👉 go to home page

    return render_template('login.html')


@app.route('/dashboard')
def dashboard():
    if 'user' in session:
        total_users = User.query.count()
        total_visitors = Visitor.query.count()

        return render_template('dashboard.html',
                               user=session['user'],
                               users=total_users,
                               visitors=total_visitors)
    else:
        return redirect('/login')


@app.route('/')
def home():
    if 'user' not in session:
        return redirect('/login')   # 👉 force login first

    return render_template('index.html')


@app.route('/orders')
def orders():
    all_orders = Order.query.all()
    total = sum(item.price * item.quantity for item in all_orders)

    return render_template('orders.html',
                           orders=all_orders,
                           total=total)

@app.route('/about')
def about():
    return render_template('about.html')



@app.route('/contact', methods=['GET', 'POST'])
def contact():
    if request.method == 'POST':
        flash("Form submitted successfully! 🎉")
        return redirect('/contact')

    return render_template('contact.html')

@app.route('/cakes')
def cakes():
    cakes = Cake.query.all()
    return render_template('cakes.html', cakes=cakes)



@app.route('/add_to_cart/<int:cake_id>')
def add_to_cart(cake_id):
    cake = Cake.query.get(cake_id)

    existing = Order.query.filter_by(cake_name=cake.name).first()

    if existing:
        existing.quantity += 1
    else:
        order = Order(cake_name=cake.name, price=cake.price, quantity=1)
        db.session.add(order)

    db.session.commit()
    return redirect('/cakes')

@app.route('/increase/<int:id>')
def increase(id):
    item = Order.query.get(id)
    item.quantity += 1
    db.session.commit()
    return redirect('/orders')

@app.route('/decrease/<int:id>')
def decrease(id):
    item = Order.query.get(id)
    if item.quantity > 1:
        item.quantity -= 1
    else:
        db.session.delete(item)
    db.session.commit()
    return redirect('/orders')

@app.route('/payment')
def payment():
    all_orders = Order.query.all()
    total = sum(item.price * item.quantity for item in all_orders)
    return render_template('payment.html', total=total)


@app.route('/success')
def success():
    return render_template('success.html')

@app.route('/clear_cart')
def clear_cart():
    Order.query.delete()
    db.session.commit()
    return redirect('/cakes')


# ---------------- RUN ----------------
if __name__ == '__main__':
    with app.app_context():
        db.create_all()

        # ✅ ADD SAMPLE CAKES
        if Cake.query.count() == 0:
            cake1 = Cake(name="Chocolate Cake", price=450, image="cake1.jpg")
            cake2 = Cake(name="Red Velvet Cake", price=500, image="cake2.jpg")
            cake3 = Cake(name="Black Forest Cake", price=400, image="cake3.jpg")
            cake4 = Cake(name="Cheese Cake", price=600, image="cake4.jpg")
            cake5 = Cake(name="Fruit Cake", price=550, image="cake5.jpg")
            cake6 = Cake(name="Butterscotch Cake", price=400, image="cake6.jpg")
            cake7 = Cake(name="Mango Cake", price=400, image="cake7.jpg")
            cake8 = Cake(name="Blueberry Cake", price=450, image="cake8.jpg")
            cake9 = Cake(name="Sponge Cake", price=500, image="cake9.jpg")
            cake10 = Cake(name="Lotus Biscoff Cheese Cake", price=800, image="cake10.jpg")

            db.session.add_all([cake1, cake2, cake3,cake4,cake5,cake6,cake7,cake8,cake9,cake10])
            db.session.commit()

    if __name__ == "__main__":
     app.run()