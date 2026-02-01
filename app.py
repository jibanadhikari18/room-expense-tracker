from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from flask_wtf import FlaskForm
from wtforms import StringField, SelectField, FloatField, SubmitField
from wtforms.validators import DataRequired
from models import db, Expense
from datetime import date
from collections import defaultdict

app = Flask(__name__)
app.config['SECRET_KEY'] = 'secret_key_123_change_later'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///expenses.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)

# Tumhare names
PERSONS = ['JIBAN', 'SANAJ', 'BILSON', 'ELYAS']

class ExpenseForm(FlaskForm):
    person = SelectField('Person', choices=[(p, p) for p in PERSONS], validators=[DataRequired()])
    product = StringField('Product/Item', validators=[DataRequired()])
    price = FloatField('Price (₹)', validators=[DataRequired()])
    submit = SubmitField('Add Expense')

@app.route('/', methods=['GET', 'POST'])
def home():
    form = ExpenseForm()
    if form.validate_on_submit():
        expense = Expense(person=form.person.data, product=form.product.data,
                          price=form.price.data)
        db.session.add(expense)
        db.session.commit()
        flash('Expense add ho gaya!')
        return redirect(url_for('home'))
    
    with app.app_context():
        db.create_all()
    
    all_expenses = Expense.query.order_by(Expense.exp_date.desc()).all()
    
    daily_totals = defaultdict(float)
    person_totals = defaultdict(float)
    for exp in all_expenses:
        daily_totals[exp.exp_date] += exp.price
        person_totals[exp.person] += exp.price
    
    return render_template('home.html', form=form, expenses=all_expenses,
                          daily_totals=dict(daily_totals), person_totals=dict(person_totals))

@app.route('/delete/<int:id>')
def delete(id):
    with app.app_context():
        exp = Expense.query.get_or_404(id)
        db.session.delete(exp)
        db.session.commit()
    flash('Expense delete ho gaya!')
    return redirect(url_for('home'))

# PWA Routes - FIXED VERSION
@app.route('/manifest.json')
def manifest():
    return jsonify({
        "name": "Room Expense Tracker",
        "short_name": "Expense4",
        "description": "JIBAN SANAJ BILSON ELYAS ke expenses track karo",
        "start_url": "/",
        "display": "standalone",
        "background_color": "#ffffff",
        "theme_color": "#28a745",
        "icons": [{
            "src": "https://via.placeholder.com/192x192/28a745/ffffff?text=%E2%82%B9",
            "sizes": "192x192",
            "type": "image/png"
        }]
    })

@app.route('/sw.js')
def service_worker():
    return '''
const CACHE_NAME = "expense-v1";
const urlsToCache = ["/"];

self.addEventListener("install", event => {
  event.waitUntil(
    caches.open(CACHE_NAME)
      .then(cache => cache.addAll(urlsToCache))
  );
});

self.addEventListener("fetch", event => {
  event.respondWith(
    caches.match(event.request)
      .then(response => response || fetch(event.request))
  );
});
'''

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
