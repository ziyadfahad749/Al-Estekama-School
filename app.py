from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
from pathlib import Path

app = Flask(__name__)
app.config['SECRET_KEY'] = 'change-this-before-deployment'
DATABASE = Path(__file__).resolve().parent / 'school.db'

def connect_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    conn.execute('PRAGMA foreign_keys = ON')
    return conn

def create_database():
    with connect_db() as conn:
        conn.executescript('''
        CREATE TABLE IF NOT EXISTS teachers (
            teacher_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL, department TEXT NOT NULL, subject TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS grades (
            grade_id INTEGER PRIMARY KEY AUTOINCREMENT,
            teacher_id INTEGER NOT NULL, student_ref TEXT NOT NULL,
            mark REAL NOT NULL CHECK(mark >= 0 AND mark <= 100),
            FOREIGN KEY(teacher_id) REFERENCES teachers(teacher_id)
        );
        CREATE VIEW IF NOT EXISTS teacher_grade_view AS
        SELECT teachers.name AS teacher_name, teachers.department,
               grades.student_ref, grades.mark
        FROM teachers JOIN grades ON teachers.teacher_id = grades.teacher_id;
        ''')
        if conn.execute('SELECT COUNT(*) FROM teachers').fetchone()[0] == 0:
            conn.executemany('INSERT INTO teachers(name,department,subject) VALUES(?,?,?)', [
                ('Fatma Hamed','Science','Biology'), ('Khalid Salim','Mathematics','Mathematics'),
                ('Mona Rashid','English','English'), ('Ali Nasser','Information Technology','Computing')])
        if conn.execute('SELECT COUNT(*) FROM grades').fetchone()[0] == 0:
            conn.executemany('INSERT INTO grades(teacher_id,student_ref,mark) VALUES(?,?,?)', [
                (1,'ST001',85),(1,'ST002',91),(2,'ST003',78),(2,'ST004',88),(3,'ST005',82),(4,'ST006',95)])

@app.route('/')
def home():
    with connect_db() as conn:
        teachers = conn.execute('SELECT * FROM teachers ORDER BY teacher_id').fetchall()
    return render_template('index.html', teachers=teachers)

@app.route('/grades')
def grades():
    with connect_db() as conn:
        records = conn.execute('SELECT * FROM teacher_grade_view ORDER BY student_ref').fetchall()
    return render_template('grades.html', records=records)

@app.route('/teachers/add', methods=['POST'])
def add_teacher():
    name = request.form.get('name','').strip()
    department = request.form.get('department','').strip()
    subject = request.form.get('subject','').strip()
    if not all([name, department, subject]):
        flash('Please complete all fields.', 'error')
        return redirect(url_for('home'))
    with connect_db() as conn:
        conn.execute('INSERT INTO teachers(name,department,subject) VALUES(?,?,?)', (name,department,subject))
    flash('Teacher added successfully.', 'success')
    return redirect(url_for('home'))

if __name__ == '__main__':
    create_database()
    app.run(debug=True)  # Local coursework use only.
