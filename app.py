from flask import Flask, render_template, request, redirect, url_for, session, flash

import pymysql
pymysql.install_as_MySQLdb()

from flask_mysqldb import MySQL
from werkzeug.utils import secure_filename
import os
import joblib

app = Flask(__name__)

app.secret_key = "my_secret_key_123"

UPLOAD_FOLDER = "static/uploads"

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

# MySQL Connection
app.config['MYSQL_HOST'] = os.environ.get('MYSQL_HOST', 'localhost')
app.config['MYSQL_USER'] = os.environ.get('MYSQL_USER', 'root')
app.config['MYSQL_PASSWORD'] = os.environ.get('MYSQL_PASSWORD', '')
app.config['MYSQL_DB'] = os.environ.get('MYSQL_DB', 'intern_prediction')
app.config['MYSQL_PORT'] = int(os.environ.get('MYSQL_PORT', 3306))

mysql = MySQL(app)

model = joblib.load("model/intern_performance_model.pkl")

def get_admin():

    cur = mysql.connection.cursor()

    cur.execute(
        "SELECT * FROM admin WHERE email=%s",
        (session['admin'],)
    )

    admin = cur.fetchone()

    cur.close()

    return admin

# ---------------- HOME PAGE ----------------
@app.route('/')
def home():

    return render_template('index.html')
# ---------------- LOGIN ----------------
@app.route('/login', methods=['POST'])
def login():

    email = request.form['email']
    password = request.form['password']

    cur = mysql.connection.cursor()

    cur.execute(
        "SELECT * FROM admin WHERE email=%s AND password=%s",
        (email, password)
    )

    admin = cur.fetchone()

    cur.close()

    if admin:
        session['admin'] = email
        return redirect('/dashboard')

    else:
        return render_template(
            'index.html',
            login_error="Invalid email or password",
            openLogin=True
        )


# ---------------- CONTACT ----------------
@app.route('/contact', methods=['POST'])
def contact():

    name = request.form['name']
    email = request.form['email']
    message = request.form['message']

    cur = mysql.connection.cursor()

    cur.execute(
        """
        INSERT INTO contact_messages
        (name,email,message)
        VALUES(%s,%s,%s)
        """,
        (name,email,message)
    )

    mysql.connection.commit()
    cur.close()

    flash("Message Sent Successfully")
    return redirect('/#contact')
# ---------------- VERIFY ----------------
@app.route('/verify')
def verify():

    return render_template('verify.html')

# ---------------- VERIFY EMAIL ----------------
@app.route('/verify_email', methods=['POST'])
def verify_email():

    email = request.form['email']

    cur = mysql.connection.cursor()

    cur.execute(
        "SELECT * FROM admin WHERE email=%s",
        (email,)
    )

    user = cur.fetchone()

    cur.close()

    if user:

        session['reset_email'] = email

        return redirect('/password')

    return render_template(
        'verify.html',
        error="Email not found"
    )
# ---------------- PASSWORD ----------------
@app.route('/password')
def password():

    if 'reset_email' not in session:
        return redirect('/verify')

    return render_template('password.html')

# ---------------- UPDATE PASSWORD ----------------
@app.route('/update_password', methods=['POST'])
def update_password():

    if 'reset_email' not in session:
        return redirect('/verify')

    new_password = request.form['new_password']
    confirm_password = request.form['confirm_password']

    if new_password != confirm_password:

        return render_template(
            'password.html',
            error="Passwords do not match"
        )

    email = session.get('reset_email')

    cur = mysql.connection.cursor()

    cur.execute(
        """
        UPDATE admin
        SET password=%s
        WHERE email=%s
        """,
        (new_password, email)
    )

    mysql.connection.commit()

    cur.close()

    session.pop('reset_email', None)

    return redirect('/success')

# ---------------- SUCCESS ----------------
@app.route('/success')
def success():

    return render_template('success.html')

# ---------------- DASHBOARD ----------------
@app.route('/dashboard')
def dashboard():

    if 'admin' not in session:
        return redirect('/')

    admin = get_admin()

    cur = mysql.connection.cursor()

    # Cards
    cur.execute("SELECT COUNT(*) FROM interns")
    total_interns = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM interns WHERE performance_score >= 90")
    excellent_count = cur.fetchone()[0]

    cur.execute("""
        SELECT COUNT(*)
        FROM interns
        WHERE performance_score >= 60
        AND performance_score < 90
    """)
    good_count = cur.fetchone()[0]

    cur.execute("""
        SELECT COUNT(*)
        FROM interns
        WHERE performance_score < 60
    """)
    needs_count = cur.fetchone()[0]

    # Chart averages
    cur.execute("""
        SELECT
            AVG(attendance),
            AVG(project_score),
            AVG(task_score),
            AVG(performance_score)
        FROM interns
    """)

    chart_data = cur.fetchone()

    avg_attendance = round(chart_data[0] or 0)
    avg_project = round(chart_data[1] or 0)
    avg_task = round(chart_data[2] or 0)
    avg_performance = round(chart_data[3] or 0)

    cur.close()

    return render_template(
        'dashboard.html',
        admin=admin,

        total_interns=total_interns,
        excellent_count=excellent_count,
        good_count=good_count,
        needs_count=needs_count,

        avg_attendance=avg_attendance,
        avg_project=avg_project,
        avg_task=avg_task,
        avg_performance=avg_performance
    )

# ---------------- ADD INTERN ----------------
@app.route('/add_intern', methods=['GET', 'POST'])
def add_intern():

    if 'admin' not in session:
        return redirect('/')

    admin = get_admin()

    if request.method == 'POST':

        intern_id = request.form['intern_id']
        intern_name = request.form['intern_name']
        department = request.form['department']
        project_score = float(request.form['project_score'])
        attendance = float(request.form['attendance'])
        task_score = float(request.form['task_score'])
        start_date = request.form['start_date']
        end_date = request.form['end_date']

        cur = mysql.connection.cursor()

        cur.execute("""
            INSERT INTO interns
            (intern_id, intern_name, department,
             project_score, attendance, task_score, performance_score, start_date, end_date)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        """, (
            intern_id,
            intern_name,
            department,
            project_score,
            attendance,
            task_score,
            None,
            start_date,
            end_date
        ))

        mysql.connection.commit()
        cur.close()

        return render_template(
            'add_intern.html',
            admin=admin,
            success="Intern Added Successfully!"
        )

    return render_template('add_intern.html', admin=admin)

# ---------------- VIEW INTERN ----------------
@app.route('/view_intern')
def view_intern():

    if 'admin' not in session:
        return redirect('/')

    admin = get_admin()

    cur = mysql.connection.cursor()

    cur.execute("""
        SELECT id,
               intern_id,
               intern_name,
               department,
               project_score,
               attendance,
               task_score,
               performance_score,
               start_date,
               end_date
        FROM interns
    """)

    interns = cur.fetchall()

    cur.execute("""
        SELECT DISTINCT department
        FROM interns
        ORDER BY department
    """)
    departments = cur.fetchall()

    cur.close()

    return render_template(
        'view_intern.html',
        interns=interns,
        departments=departments,
        admin=admin
    )


# ---------------- EDIT INTERN ----------------
@app.route('/edit_intern/<int:id>')
def edit_intern(id):

    if 'admin' not in session:
        return redirect('/')

    admin = get_admin()

    cur = mysql.connection.cursor()

    cur.execute(
        "SELECT * FROM interns WHERE id=%s",
        (id,)
    )

    intern = cur.fetchone()

    cur.close()

    return render_template(
        'edit_intern.html',
        intern=intern,
        admin=admin
    )


# ---------------- UPDATE INTERN ----------------
@app.route('/update_intern/<int:id>', methods=['POST'])
def update_intern(id):
    
    if 'admin' not in session:
        return redirect('/')

    intern_id = request.form['intern_id']
    intern_name = request.form['intern_name']
    department = request.form['department']
    project_score = float(request.form['project_score'])
    attendance = request.form['attendance']
    task_score = request.form['task_score']

    cur = mysql.connection.cursor()

    cur.execute("""
        UPDATE interns
        SET intern_id=%s,
            intern_name=%s,
            department=%s,
            project_score=%s,
            attendance=%s,
            task_score=%s
        WHERE id=%s
    """, (
        intern_id,
        intern_name,
        department,
        project_score,
        attendance,
        task_score,
        id
    ))

    mysql.connection.commit()

    cur.close()

    return redirect('/view_intern')


# ---------------- DELETE INTERN ----------------
@app.route('/delete_intern/<int:id>')
def delete_intern(id):

    if 'admin' not in session:
        return redirect('/')

    cur = mysql.connection.cursor()

    cur.execute(
        "DELETE FROM interns WHERE id=%s",
        (id,)
    )

    mysql.connection.commit()

    cur.close()

    return redirect('/view_intern')

# ---------------- PREDICTION ----------------
@app.route('/prediction')
def prediction():

    if 'admin' not in session:
        return redirect('/')

    admin = get_admin()

    return render_template(
        'prediction.html',
        admin=admin,
        intern=None,
        predicted_score=None,
        grade=None
    )

# ---------------- FETCH ----------------
@app.route('/fetch_intern', methods=['POST'])
def fetch_intern():

    if 'admin' not in session:
        return redirect('/')

    admin = get_admin()

    intern_id = request.form['intern_id']

    cur = mysql.connection.cursor()

    cur.execute("""
        SELECT intern_id,
               intern_name,
               attendance,
               project_score,
               task_score
        FROM interns
        WHERE intern_id=%s
    """, (intern_id,))

    intern = cur.fetchone()

    cur.close()

    if not intern:
        return render_template(
            'prediction.html',
            admin=admin,
            intern=None,
            predicted_score=None,
            grade=None,
            error="Intern ID not found"
        )
    return render_template(
    'prediction.html',
    admin=admin,
    intern=intern,
    predicted_score=None,
    grade=None
)

# ---------------- PREDICTION ----------------
@app.route('/predict', methods=['POST'])
def predict():

    if 'admin' not in session:
        return redirect('/')

    admin = get_admin()

    # Get Intern ID from hidden field
    intern_id = request.form['intern_id']

    cur = mysql.connection.cursor()

    # Fetch intern details from database
    cur.execute("""
        SELECT intern_name,
            attendance,
            project_score,
            task_score
        FROM interns
        WHERE intern_id=%s
    """, (intern_id,))

    intern_data = cur.fetchone()

    if not intern_data:
        cur.close()

        return render_template(
            'prediction.html',
            admin=admin,
            error="Intern not found",
            intern=None,
            predicted_score=None,
            grade=None
        )

    intern_name = intern_data[0]
    attendance = float(intern_data[1])
    project_score = float(intern_data[2])
    task_score = float(intern_data[3])

    # ML Prediction
    prediction = model.predict([
        [attendance, project_score, task_score]
    ])

    predicted_score = round(float(prediction[0]), 2)

    # Grade Calculation
    if predicted_score >= 90:
        grade = "Excellent"
    elif predicted_score >= 60:
        grade = "Good"
    else:
        grade = "Needs Improvement"

    # Save predicted score
    cur.execute("""
        UPDATE interns
        SET performance_score=%s
        WHERE intern_id=%s
    """, (
        predicted_score,
        intern_id
    ))

    mysql.connection.commit()
    cur.close()

    # Send data back to page
    return render_template(
        'prediction.html',
        admin=admin,
        intern=(
            intern_id,
            intern_name,
            attendance,
            project_score,
            task_score
        ),
        predicted_score=predicted_score,
        grade=grade
    )


# ---------------- REPORTS ----------------
@app.route('/reports')
def reports():

    if 'admin' not in session:
        return redirect('/')

    admin = get_admin()

    cur = mysql.connection.cursor()

    cur.execute("""
        SELECT
            intern_id,
            intern_name,
            department,
            project_score,
            attendance,
            performance_score,
            start_date,
            end_date
        FROM interns
    """)

    interns = cur.fetchall()

    cur.close()

    return render_template(
        'reports.html',
        interns=interns,
        admin=admin
    )

# ---------------- SETTINGS ----------------
@app.route('/settings')
def settings():

    if 'admin' not in session:
        return redirect('/')

    cur = mysql.connection.cursor()

    cur.execute(
        "SELECT * FROM admin WHERE email=%s",
        (session['admin'],)
    )

    admin = cur.fetchone()

    cur.close()

    return render_template(
        'settings.html',
        admin=admin
    )

# ---------------- UPDATE THEME ----------------
@app.route('/update_theme', methods=['POST'])
def update_theme():

    if 'admin' not in session:
        return redirect('/')

    theme = request.form['theme']

    cur = mysql.connection.cursor()

    cur.execute("""
        UPDATE admin
        SET theme=%s
        WHERE email=%s
    """, (
        theme,
        session['admin']
    ))

    mysql.connection.commit()
    cur.close()

    return redirect('/settings')

# ---------------- UPDATE PROFILE ----------------
@app.route('/update_profile', methods=['POST'])
def update_profile():

    if 'admin' not in session:
        return redirect('/')

    full_name = request.form['full_name']
    email = request.form['email']
    department = request.form['department']
    designation = request.form['designation']

    cur = mysql.connection.cursor()

    # Get existing image
    cur.execute(
        "SELECT profile_photo FROM admin WHERE email=%s",
        (session['admin'],)
    )

    old_data = cur.fetchone()
    profile_photo = old_data[0]

    # Check if new image uploaded
    if 'profileImage' in request.files:

        image = request.files['profileImage']

        if image.filename != "":

            filename = secure_filename(image.filename)

            image.save(
                os.path.join(
                    app.config['UPLOAD_FOLDER'],
                    filename
                )
            )

            profile_photo = filename

    cur.execute("""
        UPDATE admin
        SET full_name=%s,
            email=%s,
            department=%s,
            designation=%s,
            profile_photo=%s
        WHERE email=%s
    """,
    (
        full_name,
        email,
        department,
        designation,
        profile_photo,
        session['admin']
    ))

    mysql.connection.commit()

    if email != session['admin']:
        session['admin'] = email

    cur.close()

    return redirect('/settings')

# ---------------- CHANGE PASSWORD ----------------
@app.route('/change_password', methods=['POST'])
def change_password():

    if 'admin' not in session:
        return redirect('/')

    current_pass = request.form['current_password']
    new_pass = request.form['new_password']
    confirm_pass = request.form['confirm_password']

    cur = mysql.connection.cursor()

    cur.execute(
        "SELECT * FROM admin WHERE email=%s",
        (session['admin'],)
    )

    admin = cur.fetchone()

    if admin[2] != current_pass:

        cur.close()

        return render_template(
            'settings.html',
            admin=admin,
            password_error="Current password is incorrect"
        )

    if new_pass != confirm_pass:

        cur.close()

        return render_template(
            'settings.html',
            admin=admin,
            password_error="New password and confirm password do not match"
        )

    cur.execute("""
        UPDATE admin
        SET password=%s
        WHERE email=%s
    """,
    (
        new_pass,
        session['admin']
    ))

    mysql.connection.commit()

    cur.execute(
        "SELECT * FROM admin WHERE email=%s",
        (session['admin'],)
    )

    admin = cur.fetchone()

    cur.close()

    return render_template(
        'settings.html',
        admin=admin,
        password_success="Password updated successfully"
    )

# ---------------- LOGOUT ----------------
@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')

if __name__ == "__main__":
    app.run(debug=True)
