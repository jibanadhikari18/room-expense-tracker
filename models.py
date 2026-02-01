from flask_sqlalchemy import SQLAlchemy
from datetime import date

db = SQLAlchemy()

class Expense(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    person = db.Column(db.String(50), nullable=False)  # JIBAN, SANAJ etc.
    product = db.Column(db.String(100), nullable=False)
    price = db.Column(db.Float, nullable=False)
    exp_date = db.Column(db.Date, default=date.today)

    def __repr__(self):
        return f'<Expense {self.product}: {self.price} by {self.person}>'
