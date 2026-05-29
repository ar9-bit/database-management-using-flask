from flask import Flask, render_template, request, redirect, session
from pymongo import MongoClient
from flask_bcrypt import Bcrypt

app = Flask(__name__)
app.secret_key = "supersecretkey"

# MongoDB Connection
client = MongoClient("mongodb://localhost:27017/")
db = client["studentDB"]
users = db["users"]

bcrypt = Bcrypt(app)

# ---------------- SIGNUP ----------------

@app.route('/signup', methods=['GET', 'POST'])
def signup():

    if request.method == 'POST':

        username = request.form.get('username')
        password = request.form.get('password')

        if users.find_one({"username": username}):
            return "User already exists!"

        hashed_password = bcrypt.generate_password_hash(
            password
        ).decode('utf-8')

        users.insert_one({
            "username": username,
            "password": hashed_password,
            "subjects": []
        })

        return redirect('/')

    return render_template('signup.html')


# ---------------- LOGIN ----------------

@app.route('/', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        username = request.form.get('username')
        password = request.form.get('password')

        user = users.find_one({
            "username": username
        })

        if user and bcrypt.check_password_hash(
            user['password'],
            password
        ):

            session['user'] = username
            return redirect('/dashboard')

        return "Invalid Credentials!"

    return render_template('login.html')


# ---------------- DASHBOARD ----------------

@app.route('/dashboard')
def dashboard():

    if 'user' in session:

        user = users.find_one({
            "username": session['user']
        })

        subjects = user.get(
            "subjects",
            []
        )

        return render_template(
            "dashboard.html",
            subjects=subjects
        )

    return redirect('/')


# ---------------- ADD SUBJECT ----------------

@app.route('/add_subject', methods=['POST'])
def add_subject():

    if 'user' in session:

        subject_name = request.form.get('subject')
        grade = request.form.get('grade').upper()

        # D = Fail
        if grade == "D":
            status = "Fail"
        else:
            status = "Pass"

        users.update_one(
            {
                "username": session['user']
            },
            {
                "$push": {
                    "subjects": {
                        "name": subject_name,
                        "grade": grade,
                        "status": status
                    }
                }
            }
        )

    return redirect('/dashboard')


# ---------------- DELETE SUBJECT ----------------

@app.route('/delete_subject/<subject_name>')
def delete_subject(subject_name):

    if 'user' in session':

        users.update_one(
            {
                "username": session['user']
            },
            {
                "$pull": {
                    "subjects": {
                        "name": subject_name
                    }
                }
            }
        )

    return redirect('/dashboard')


# ---------------- LOGOUT ----------------

@app.route('/logout')
def logout():

    session.pop('user', None)
    return redirect('/')


if __name__ == "__main__":
    app.run(debug=True)