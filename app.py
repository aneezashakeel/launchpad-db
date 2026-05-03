from flask import Flask, render_template, request, redirect, url_for
import mysql.connector

app = Flask(__name__)

def get_db():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="Password123",
        database="launchpad_db"
    )

# ─────────────────────────────────────────────
# HOME / DASHBOARD
# ─────────────────────────────────────────────
@app.route('/')
def index():
    db = get_db()
    cur = db.cursor(dictionary=True)
    cur.execute("SELECT * FROM application_summary ORDER BY applied_date DESC")
    applications = cur.fetchall()
    cur.execute("SELECT status, COUNT(*) as count FROM application GROUP BY status")
    stats = {row['status']: row['count'] for row in cur.fetchall()}
    db.close()
    return render_template('index.html', applications=applications, stats=stats)

# ─────────────────────────────────────────────
# APPLICATIONS CRUD
# ─────────────────────────────────────────────
@app.route('/applications/add', methods=['GET', 'POST'])
def app_add():
    db = get_db()
    cur = db.cursor(dictionary=True)
    if request.method == 'POST':
        cur.execute(
            "INSERT INTO application (user_id, posting_id, status, applied_date, notes) VALUES (%s,%s,%s,%s,%s)",
            (request.form['user_id'], request.form['posting_id'],
             request.form['status'], request.form['applied_date'], request.form['notes'])
        )
        db.commit()
        db.close()
        return redirect(url_for('index'))
    cur.execute("SELECT user_id, name FROM user")
    users = cur.fetchall()
    cur.execute("SELECT jp.posting_id, jp.title, c.name as company FROM job_posting jp JOIN company c ON jp.company_id=c.company_id")
    postings = cur.fetchall()
    db.close()
    return render_template('app_add.html', users=users, postings=postings)

@app.route('/applications/edit/<int:app_id>', methods=['GET', 'POST'])
def app_edit(app_id):
    db = get_db()
    cur = db.cursor(dictionary=True)
    if request.method == 'POST':
        cur.execute(
            "UPDATE application SET user_id=%s, posting_id=%s, status=%s, applied_date=%s, notes=%s WHERE app_id=%s",
            (request.form['user_id'], request.form['posting_id'],
             request.form['status'], request.form['applied_date'],
             request.form['notes'], app_id)
        )
        db.commit()
        db.close()
        return redirect(url_for('index'))
    cur.execute("SELECT * FROM application WHERE app_id=%s", (app_id,))
    application = cur.fetchone()
    cur.execute("SELECT user_id, name FROM user")
    users = cur.fetchall()
    cur.execute("SELECT jp.posting_id, jp.title, c.name as company FROM job_posting jp JOIN company c ON jp.company_id=c.company_id")
    postings = cur.fetchall()
    db.close()
    return render_template('app_edit.html', application=application, users=users, postings=postings)

@app.route('/applications/delete/<int:app_id>')
def app_delete(app_id):
    db = get_db()
    cur = db.cursor()
    cur.execute("DELETE FROM application WHERE app_id=%s", (app_id,))
    db.commit()
    db.close()
    return redirect(url_for('index'))

# ─────────────────────────────────────────────
# USERS CRUD
# ─────────────────────────────────────────────
@app.route('/users')
def users():
    db = get_db()
    cur = db.cursor(dictionary=True)
    cur.execute("SELECT * FROM user ORDER BY user_id")
    users = cur.fetchall()
    db.close()
    return render_template('users.html', users=users)

@app.route('/users/add', methods=['GET', 'POST'])
def user_add():
    if request.method == 'POST':
        db = get_db()
        cur = db.cursor()
        cur.execute(
            "INSERT INTO user (name, email, grad_year, university) VALUES (%s,%s,%s,%s)",
            (request.form['name'], request.form['email'],
             request.form['grad_year'], request.form['university'])
        )
        db.commit()
        db.close()
        return redirect(url_for('users'))
    return render_template('user_add.html')

@app.route('/users/edit/<int:user_id>', methods=['GET', 'POST'])
def user_edit(user_id):
    db = get_db()
    cur = db.cursor(dictionary=True)
    if request.method == 'POST':
        cur.execute(
            "UPDATE user SET name=%s, email=%s, grad_year=%s, university=%s WHERE user_id=%s",
            (request.form['name'], request.form['email'],
             request.form['grad_year'], request.form['university'], user_id)
        )
        db.commit()
        db.close()
        return redirect(url_for('users'))
    cur.execute("SELECT * FROM user WHERE user_id=%s", (user_id,))
    user = cur.fetchone()
    db.close()
    return render_template('user_edit.html', user=user)

@app.route('/users/delete/<int:user_id>')
def user_delete(user_id):
    db = get_db()
    cur = db.cursor()
    cur.execute("DELETE FROM user WHERE user_id=%s", (user_id,))
    db.commit()
    db.close()
    return redirect(url_for('users'))

# ─────────────────────────────────────────────
# COMPANIES CRUD
# ─────────────────────────────────────────────
@app.route('/companies')
def companies():
    db = get_db()
    cur = db.cursor(dictionary=True)
    cur.execute("SELECT * FROM company ORDER BY company_id")
    companies = cur.fetchall()
    db.close()
    return render_template('companies.html', companies=companies)

@app.route('/companies/add', methods=['GET', 'POST'])
def company_add():
    if request.method == 'POST':
        db = get_db()
        cur = db.cursor()
        cur.execute(
            "INSERT INTO company (name, industry, website, location) VALUES (%s,%s,%s,%s)",
            (request.form['name'], request.form['industry'],
             request.form['website'], request.form['location'])
        )
        db.commit()
        db.close()
        return redirect(url_for('companies'))
    return render_template('company_add.html')

@app.route('/companies/edit/<int:company_id>', methods=['GET', 'POST'])
def company_edit(company_id):
    db = get_db()
    cur = db.cursor(dictionary=True)
    if request.method == 'POST':
        cur.execute(
            "UPDATE company SET name=%s, industry=%s, website=%s, location=%s WHERE company_id=%s",
            (request.form['name'], request.form['industry'],
             request.form['website'], request.form['location'], company_id)
        )
        db.commit()
        db.close()
        return redirect(url_for('companies'))
    cur.execute("SELECT * FROM company WHERE company_id=%s", (company_id,))
    company = cur.fetchone()
    db.close()
    return render_template('company_edit.html', company=company)

@app.route('/companies/delete/<int:company_id>')
def company_delete(company_id):
    db = get_db()
    cur = db.cursor()
    cur.execute("DELETE FROM company WHERE company_id=%s", (company_id,))
    db.commit()
    db.close()
    return redirect(url_for('companies'))

# ─────────────────────────────────────────────
# JOB POSTINGS CRUD
# ─────────────────────────────────────────────
@app.route('/postings')
def postings():
    db = get_db()
    cur = db.cursor(dictionary=True)
    cur.execute("""
        SELECT jp.*, c.name as company_name
        FROM job_posting jp
        JOIN company c ON jp.company_id = c.company_id
        ORDER BY jp.posting_id
    """)
    postings = cur.fetchall()
    db.close()
    return render_template('postings.html', postings=postings)

@app.route('/postings/add', methods=['GET', 'POST'])
def posting_add():
    db = get_db()
    cur = db.cursor(dictionary=True)
    if request.method == 'POST':
        cur.execute(
            "INSERT INTO job_posting (company_id, title, type, location, deadline) VALUES (%s,%s,%s,%s,%s)",
            (request.form['company_id'], request.form['title'],
             request.form['type'], request.form['location'], request.form['deadline'])
        )
        db.commit()
        db.close()
        return redirect(url_for('postings'))
    cur.execute("SELECT company_id, name FROM company")
    companies = cur.fetchall()
    db.close()
    return render_template('posting_add.html', companies=companies)

@app.route('/postings/edit/<int:posting_id>', methods=['GET', 'POST'])
def posting_edit(posting_id):
    db = get_db()
    cur = db.cursor(dictionary=True)
    if request.method == 'POST':
        cur.execute(
            "UPDATE job_posting SET company_id=%s, title=%s, type=%s, location=%s, deadline=%s WHERE posting_id=%s",
            (request.form['company_id'], request.form['title'],
             request.form['type'], request.form['location'],
             request.form['deadline'], posting_id)
        )
        db.commit()
        db.close()
        return redirect(url_for('postings'))
    cur.execute("SELECT * FROM job_posting WHERE posting_id=%s", (posting_id,))
    posting = cur.fetchone()
    cur.execute("SELECT company_id, name FROM company")
    companies = cur.fetchall()
    db.close()
    return render_template('posting_edit.html', posting=posting, companies=companies)

@app.route('/postings/delete/<int:posting_id>')
def posting_delete(posting_id):
    db = get_db()
    cur = db.cursor()
    cur.execute("DELETE FROM job_posting WHERE posting_id=%s", (posting_id,))
    db.commit()
    db.close()
    return redirect(url_for('postings'))

# ─────────────────────────────────────────────
# INTERVIEWS CRUD
# ─────────────────────────────────────────────
@app.route('/interviews')
def interviews():
    db = get_db()
    cur = db.cursor(dictionary=True)
    cur.execute("""
        SELECT i.*, u.name as candidate, c.name as company, jp.title as job_title
        FROM interview i
        JOIN application a  ON i.app_id = a.app_id
        JOIN user u         ON a.user_id = u.user_id
        JOIN job_posting jp ON a.posting_id = jp.posting_id
        JOIN company c      ON jp.company_id = c.company_id
        ORDER BY i.scheduled_at DESC
    """)
    interviews = cur.fetchall()
    db.close()
    return render_template('interviews.html', interviews=interviews)

@app.route('/interviews/add', methods=['GET', 'POST'])
def interview_add():
    db = get_db()
    cur = db.cursor(dictionary=True)
    if request.method == 'POST':
        cur.execute(
            "INSERT INTO interview (app_id, round, format, scheduled_at, feedback) VALUES (%s,%s,%s,%s,%s)",
            (request.form['app_id'], request.form['round'],
             request.form['format'], request.form['scheduled_at'], request.form['feedback'])
        )
        db.commit()
        db.close()
        return redirect(url_for('interviews'))
    cur.execute("""
        SELECT a.app_id, u.name as candidate, c.name as company
        FROM application a
        JOIN user u ON a.user_id = u.user_id
        JOIN job_posting jp ON a.posting_id = jp.posting_id
        JOIN company c ON jp.company_id = c.company_id
    """)
    apps = cur.fetchall()
    db.close()
    return render_template('interview_add.html', apps=apps)

@app.route('/interviews/edit/<int:interview_id>', methods=['GET', 'POST'])
def interview_edit(interview_id):
    db = get_db()
    cur = db.cursor(dictionary=True)
    if request.method == 'POST':
        cur.execute(
            "UPDATE interview SET app_id=%s, round=%s, format=%s, scheduled_at=%s, feedback=%s WHERE interview_id=%s",
            (request.form['app_id'], request.form['round'],
             request.form['format'], request.form['scheduled_at'],
             request.form['feedback'], interview_id)
        )
        db.commit()
        db.close()
        return redirect(url_for('interviews'))
    cur.execute("SELECT * FROM interview WHERE interview_id=%s", (interview_id,))
    interview = cur.fetchone()
    cur.execute("""
        SELECT a.app_id, u.name as candidate, c.name as company
        FROM application a
        JOIN user u ON a.user_id = u.user_id
        JOIN job_posting jp ON a.posting_id = jp.posting_id
        JOIN company c ON jp.company_id = c.company_id
    """)
    apps = cur.fetchall()
    db.close()
    return render_template('interview_edit.html', interview=interview, apps=apps)

@app.route('/interviews/delete/<int:interview_id>')
def interview_delete(interview_id):
    db = get_db()
    cur = db.cursor()
    cur.execute("DELETE FROM interview WHERE interview_id=%s", (interview_id,))
    db.commit()
    db.close()
    return redirect(url_for('interviews'))

# ─────────────────────────────────────────────
# CONTACTS CRUD
# ─────────────────────────────────────────────
@app.route('/contacts')
def contacts():
    db = get_db()
    cur = db.cursor(dictionary=True)
    cur.execute("""
        SELECT ct.*, c.name as company_name
        FROM contact ct
        JOIN company c ON ct.company_id = c.company_id
        ORDER BY ct.contact_id
    """)
    contacts = cur.fetchall()
    db.close()
    return render_template('contacts.html', contacts=contacts)

@app.route('/contacts/add', methods=['GET', 'POST'])
def contact_add():
    db = get_db()
    cur = db.cursor(dictionary=True)
    if request.method == 'POST':
        cur.execute(
            "INSERT INTO contact (company_id, app_id, name, role, email, linkedin) VALUES (%s,%s,%s,%s,%s,%s)",
            (request.form['company_id'],
             request.form['app_id'] if request.form['app_id'] else None,
             request.form['name'], request.form['role'],
             request.form['email'], request.form['linkedin'])
        )
        db.commit()
        db.close()
        return redirect(url_for('contacts'))
    cur.execute("SELECT company_id, name FROM company")
    companies = cur.fetchall()
    cur.execute("SELECT app_id FROM application")
    apps = cur.fetchall()
    db.close()
    return render_template('contact_add.html', companies=companies, apps=apps)

@app.route('/contacts/edit/<int:contact_id>', methods=['GET', 'POST'])
def contact_edit(contact_id):
    db = get_db()
    cur = db.cursor(dictionary=True)
    if request.method == 'POST':
        cur.execute(
            "UPDATE contact SET company_id=%s, app_id=%s, name=%s, role=%s, email=%s, linkedin=%s WHERE contact_id=%s",
            (request.form['company_id'],
             request.form['app_id'] if request.form['app_id'] else None,
             request.form['name'], request.form['role'],
             request.form['email'], request.form['linkedin'], contact_id)
        )
        db.commit()
        db.close()
        return redirect(url_for('contacts'))
    cur.execute("SELECT * FROM contact WHERE contact_id=%s", (contact_id,))
    contact = cur.fetchone()
    cur.execute("SELECT company_id, name FROM company")
    companies = cur.fetchall()
    cur.execute("SELECT app_id FROM application")
    apps = cur.fetchall()
    db.close()
    return render_template('contact_edit.html', contact=contact, companies=companies, apps=apps)

@app.route('/contacts/delete/<int:contact_id>')
def contact_delete(contact_id):
    db = get_db()
    cur = db.cursor()
    cur.execute("DELETE FROM contact WHERE contact_id=%s", (contact_id,))
    db.commit()
    db.close()
    return redirect(url_for('contacts'))

# ─────────────────────────────────────────────
# SKILLS CRUD
# ─────────────────────────────────────────────
@app.route('/skills')
def skills():
    db = get_db()
    cur = db.cursor(dictionary=True)
    cur.execute("""
        SELECT s.*, jp.title as job_title, c.name as company
        FROM skill s
        JOIN job_posting jp ON s.posting_id = jp.posting_id
        JOIN company c ON jp.company_id = c.company_id
        ORDER BY s.skill_id
    """)
    skills = cur.fetchall()
    db.close()
    return render_template('skills.html', skills=skills)

@app.route('/skills/add', methods=['GET', 'POST'])
def skill_add():
    db = get_db()
    cur = db.cursor(dictionary=True)
    if request.method == 'POST':
        cur.execute(
            "INSERT INTO skill (posting_id, skill_name, level) VALUES (%s,%s,%s)",
            (request.form['posting_id'], request.form['skill_name'], request.form['level'])
        )
        db.commit()
        db.close()
        return redirect(url_for('skills'))
    cur.execute("SELECT jp.posting_id, jp.title, c.name as company FROM job_posting jp JOIN company c ON jp.company_id=c.company_id")
    postings = cur.fetchall()
    db.close()
    return render_template('skill_add.html', postings=postings)

@app.route('/skills/edit/<int:skill_id>', methods=['GET', 'POST'])
def skill_edit(skill_id):
    db = get_db()
    cur = db.cursor(dictionary=True)
    if request.method == 'POST':
        cur.execute(
            "UPDATE skill SET posting_id=%s, skill_name=%s, level=%s WHERE skill_id=%s",
            (request.form['posting_id'], request.form['skill_name'],
             request.form['level'], skill_id)
        )
        db.commit()
        db.close()
        return redirect(url_for('skills'))
    cur.execute("SELECT * FROM skill WHERE skill_id=%s", (skill_id,))
    skill = cur.fetchone()
    cur.execute("SELECT jp.posting_id, jp.title, c.name as company FROM job_posting jp JOIN company c ON jp.company_id=c.company_id")
    postings = cur.fetchall()
    db.close()
    return render_template('skill_edit.html', skill=skill, postings=postings)

@app.route('/skills/delete/<int:skill_id>')
def skill_delete(skill_id):
    db = get_db()
    cur = db.cursor()
    cur.execute("DELETE FROM skill WHERE skill_id=%s", (skill_id,))
    db.commit()
    db.close()
    return redirect(url_for('skills'))

# ─────────────────────────────────────────────
# STATUS LOG (read-only view)
# ─────────────────────────────────────────────
@app.route('/status-log')
def status_log():
    db = get_db()
    cur = db.cursor(dictionary=True)
    cur.execute("""
        SELECT sl.*, u.name as candidate
        FROM status_log sl
        JOIN application a ON sl.app_id = a.app_id
        JOIN user u ON a.user_id = u.user_id
        ORDER BY sl.changed_at DESC
    """)
    logs = cur.fetchall()
    db.close()
    return render_template('status_log.html', logs=logs)

# ─────────────────────────────────────────────
# REPORT PAGE (aggregation)
# ─────────────────────────────────────────────
@app.route('/report')
def report():
    db = get_db()
    cur = db.cursor(dictionary=True)

    # Applications by status
    cur.execute("SELECT status, COUNT(*) as count FROM application GROUP BY status")
    by_status = cur.fetchall()

    # Applications by company
    cur.execute("""
        SELECT c.name as company, COUNT(*) as count
        FROM application a
        JOIN job_posting jp ON a.posting_id = jp.posting_id
        JOIN company c ON jp.company_id = c.company_id
        GROUP BY c.name ORDER BY count DESC
    """)
    by_company = cur.fetchall()

    # Candidates with most applications
    cur.execute("""
        SELECT u.name, COUNT(*) as total_apps,
               SUM(CASE WHEN a.status='Interview' THEN 1 ELSE 0 END) as interviews,
               SUM(CASE WHEN a.status='Offer' THEN 1 ELSE 0 END) as offers
        FROM application a
        JOIN user u ON a.user_id = u.user_id
        GROUP BY u.name ORDER BY total_apps DESC
    """)
    by_candidate = cur.fetchall()

    # Stored procedure 1: get all Interview-stage applications
    cur.callproc('get_applications_by_status', ['Interview'])
    interview_apps = []
    for result in cur.stored_results():
        interview_apps = result.fetchall()

    # Stored procedure 2: get stats for candidate 1 (calls count_interviews function internally)
    cur.callproc('get_candidate_stats', [1])
    candidate_stats = []
    for result in cur.stored_results():
        candidate_stats = result.fetchall()

    # Second view: interview_summary
    cur.execute("SELECT * FROM interview_summary ORDER BY scheduled_at DESC")
    interview_summary = cur.fetchall()

    db.close()
    return render_template('report.html',
                           by_status=by_status,
                           by_company=by_company,
                           by_candidate=by_candidate,
                           interview_apps=interview_apps,
                           candidate_stats=candidate_stats,
                           interview_summary=interview_summary)

if __name__ == '__main__':
    app.run(debug=True)
