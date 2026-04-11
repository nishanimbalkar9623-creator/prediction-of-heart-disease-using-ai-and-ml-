from flask import Flask, request, jsonify, render_template, session
import numpy as np
import pickle
from flask_cors import CORS
from werkzeug.security import check_password_hash, generate_password_hash

app = Flask(__name__)
CORS(app)
app.secret_key = "secret123"   # for session

# ✅ Load ML model
model = pickle.load(open('model.pkl', 'rb'))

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
            session['user'] = email   # ✅ store login session
            return jsonify({"status": "success", "message": "Login successful"}), 200
        else:
            return jsonify({"status": "fail", "message": "Wrong password"}), 401

    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500


# 🔐 LOGOUT (optional)
@app.route('/logout')
def logout():
    session.pop('user', None)
    return jsonify({"message": "Logged out"})


# 🔵 PREDICT API (ONLY AFTER LOGIN)
@app.route('/predict', methods=['POST'])
def predict():
    try:
        # ✅ Check if user logged in
        if 'user' not in session:
            return jsonify({
                "status": "error",
                "message": "Please login first"
            }), 401

        data = request.get_json()

        # ✅ Prepare input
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

        # ✅ Prediction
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


# 🚀 Run app
if __name__ == '__main__':
    app.run(debug=True)