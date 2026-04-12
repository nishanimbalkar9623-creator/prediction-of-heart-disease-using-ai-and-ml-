from flask import Flask, request, jsonify, render_template, session
import numpy as np
import pickle
from flask_cors import CORS
from werkzeug.security import check_password_hash, generate_password_hash
import os

app = Flask(__name__)
CORS(app)

# ✅ Secret key (better from env for deployment)
app.secret_key = os.environ.get("SECRET_KEY", "secret123")

# ✅ Load ML model safely
try:
    model = pickle.load(open('PROJECTMODEL.pkl', 'rb'))
except Exception as e:
    print("Model loading error:", e)

# ✅ User database (hashed)
users = {
    "admin@gmail.com": generate_password_hash("1234"),
    "user@gmail.com": generate_password_hash("pass123")
}

# 🏠 Home page
@app.route('/')
def home():
    return render_template('index.html')


# 🔴 LOGIN API
@app.route('/login', methods=['POST'])
def login():
    try:
        data = request.get_json()

        if not data or 'email' not in data or 'password' not in data:
            return jsonify({"status": "error", "message": "Missing data"}), 400

        email = data['email']
        password = data['password']

        if email not in users:
            return jsonify({"status": "fail", "message": "User not found"}), 404

        if check_password_hash(users[email], password):
            session['user'] = email
            return jsonify({"status": "success", "message": "Login successful"})
        else:
            return jsonify({"status": "fail", "message": "Wrong password"}), 401

    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500


# 🔐 LOGOUT
@app.route('/logout')
def logout():
    session.pop('user', None)
    return jsonify({"message": "Logged out"})


# 🔵 PREDICT API
@app.route('/predict', methods=['POST'])
def predict():
    try:
        if 'user' not in session:
            return jsonify({
                "status": "error",
                "message": "Please login first"
            }), 401

        data = request.get_json()

        if not data:
            return jsonify({"status": "error", "message": "No input data"}), 400

        input_data = np.array([
            data['age'],
            data['sex'],
            data['cp'],
            data['trestbps'],
            data['chol'],
            data['fbs'],
            data['restecg'],
            data['thalach'],
            data['exang'],
            data['oldpeak'],
            data['slope'],
            data['ca'],
            data['thal']
        ]).reshape(1, -1)

        prediction = model.predict(input_data)[0]

        return jsonify({
            "status": "success",
            "result": int(prediction)
        })

    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500


# 🚀 Required for local only (Render uses Gunicorn)
if __name__ == '__main__':
    app.run(host="0.0.0.0", port=5000)