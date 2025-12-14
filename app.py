from datetime import datetime, date
from flask import Flask, request, redirect, url_for, render_template
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///shopops.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
db = SQLAlchemy(app)





class Job(db.Model):
    """
    Database Model, will hold all available information of a job.
    
    This table stores high level data like customer name, job id, status and dates
    """
    
    #Unique ID used to identify each job
    id = db.Column(db.Integer, primary_key=True)
    
    #Client information including name, phone number and email
    client_name = db.Column(db.String(120), nullable=False)
    phone = db.Column(db.String(50), nullable=True)
    email = db.Column(db.String(120), nullable=True)
    
    #Date the job has started
    date_started = db.Column(db.Date, nullable=True)
    
    #Status of the job( New, In Progress, Issue Found, Complete )
    status = db.Column(db.String(40), nullable=False, default="New")
    
    #Date data input created
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

@app.get("/")
def index():
    jobs = Job.query.order_by(Job.id.desc()).all()
    return render_template("jobs.html", jobs=jobs)

@app.post("/jobs")
def create_job():
    try:
        client_name = request.form["client_name"].strip()
    except KeyError:
        return "Client name is required", 400
    
    if not client_name:
        return "Client name cannot be empty", 400
    
    phone = request.form.get("phone", "").strip()
    email = request.form.get("email", "").strip()
                
    #Ensure that at least phone number or email is available
    if not phone and not email:
        return "Contact info missing", 400
    
    db.session.add(Job(
        client_name=client_name,
        phone=phone or None,
        email=email or None,
    ))
    db.session.commit()
    return redirect(url_for("index"))

@app.post("/jobs/<int:job_id>/status")
def update_status(job_id):
    job = Job.query.get_or_404(job_id)
    job.status = request.form["status"]
    db.session.commit()
    return redirect(url_for("index"))

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)
