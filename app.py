from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt
import subprocess

app = Flask(__name__)
CORS(app)

# -----------------------
# DATABASE CONFIG
# -----------------------
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///users.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
bcrypt = Bcrypt(app)

# -----------------------
# USER MODEL
# -----------------------
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)

# -----------------------
# CREATE DATABASE
# -----------------------
with app.app_context():
    db.create_all()

# -----------------------
# REGISTER ROUTE
# -----------------------
@app.route('/register', methods=['POST'])
def register():
    data = request.json
    username = data.get('username')
    password = data.get('password')

    if User.query.filter_by(username=username).first():
        return jsonify({"message": "User already exists"}), 400

    hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')

    new_user = User(username=username, password=hashed_password)
    db.session.add(new_user)
    db.session.commit()

    return jsonify({"message": "User registered successfully"}), 201

# -----------------------
# LOGIN ROUTE
# -----------------------
@app.route('/login', methods=['POST'])
def login():
    data = request.json
    username = data.get('username')
    password = data.get('password')

    user = User.query.filter_by(username=username).first()

    if user and bcrypt.check_password_hash(user.password, password):
        return jsonify({"message": "Login successful"}), 200
    else:
        return jsonify({"message": "Invalid credentials"}), 401

# -----------------------
# RUN SCRIPT ROUTE
# -----------------------
@app.route('/run-script', methods=['POST'])
def run_script():
    try:
        result = subprocess.run(
            ["python", "sample.py"],
            capture_output=True,
            text=True,
            shell=True,
        )
        return jsonify({
            "output": result.stdout
        }), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# -----------------------
# RUN APP
# -----------------------
if __name__ == '__main__':
    app.run(debug=True)