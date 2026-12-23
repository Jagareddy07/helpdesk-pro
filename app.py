
import os

from flask import Flask, render_template, request, redirect, url_for, flash
from flask_login import (
    LoginManager,
    login_user,
    logout_user,
    login_required,
    current_user
)
from flask_wtf.csrf import CSRFProtect
from sqlalchemy.exc import SQLAlchemyError

from models import db, User, Ticket, TicketComment


app = Flask(__name__)


# -----------------------------------------
# APPLICATION CONFIGURATION
# -----------------------------------------

app.config["SECRET_KEY"] = os.environ.get(
    "HELPDESK_SECRET_KEY",
    "development-only-change-this-secret"
)

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///helpdesk.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

app.config["DEBUG"] = os.environ.get(
    "HELPDESK_DEBUG", "false"
).lower() == "true"


# -----------------------------------------
# INITIALIZE EXTENSIONS
# -----------------------------------------

db.init_app(app)

csrf = CSRFProtect(app)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"


@login_manager.user_loader
def load_user(user_id):
    try:
        return db.session.get(User, int(user_id))
    except (ValueError, TypeError):
        return None


# -----------------------------------------
# HOMEPAGE
# -----------------------------------------

@app.route("/")
def home():
    return render_template("index.html")


# -----------------------------------------
# REGISTRATION
# -----------------------------------------

@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")
        role = request.form.get("role", "employee")

        if not username or not email or not password:
            flash("All fields are required.")
            return redirect(url_for("register"))

        if len(username) > 100 or len(email) > 150:
            flash("Username or email is too long.")
            return redirect(url_for("register"))

        if role not in ["employee", "agent"]:
            flash("Invalid account role.")
            return redirect(url_for("register"))

        if password != confirm_password:
            flash("Passwords do not match.")
            return redirect(url_for("register"))

        if len(password) < 8:
            flash("Password must contain at least 8 characters.")
            return redirect(url_for("register"))

        existing_user = User.query.filter(
            (User.username == username) |
            (User.email == email)
        ).first()

        if existing_user:
            flash("Username or email already exists.")
            return redirect(url_for("register"))

        try:
            new_user = User(
                username=username,
                email=email,
                role=role
            )

            new_user.set_password(password)

            db.session.add(new_user)
            db.session.commit()

        except SQLAlchemyError:
            db.session.rollback()
            flash("Registration could not be completed. Please try again.")
            return redirect(url_for("register"))

        flash("Registration successful! You can now log in.")

        if role == "agent":
            return redirect(url_for("agent_login"))

        return redirect(url_for("employee_login"))

    return render_template("register.html")


# -----------------------------------------
# SHARED LOGIN HANDLER
# -----------------------------------------

def handle_login(expected_role=None):

    if current_user.is_authenticated:

        if expected_role is None:
            if current_user.role == "agent":
                return redirect(url_for("agent_dashboard"))

            return redirect(url_for("dashboard"))

        if current_user.role == expected_role:
            if expected_role == "agent":
                return redirect(url_for("agent_dashboard"))

            return redirect(url_for("dashboard"))

        logout_user()

    if request.method == "POST":

        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        user = User.query.filter_by(username=username).first()

        if user and user.check_password(password):

            if expected_role and user.role != expected_role:
                flash(
                    f"This account is not registered as a {expected_role}."
                )
                return redirect(request.url)

            login_user(user)

            flash("Login successful!")

            if user.role == "agent":
                return redirect(url_for("agent_dashboard"))

            return redirect(url_for("dashboard"))

        flash("Invalid username or password.")

    return render_template(
        "login.html",
        expected_role=expected_role
    )


# -----------------------------------------
# LOGIN ROUTES
# -----------------------------------------

@app.route("/login", methods=["GET", "POST"])
def login():
    return handle_login()


@app.route("/employee-login", methods=["GET", "POST"])
def employee_login():
    return handle_login("employee")


@app.route("/agent-login", methods=["GET", "POST"])
def agent_login():
    return handle_login("agent")


# -----------------------------------------
# CREATE SUPPORT TICKET
# -----------------------------------------

@app.route("/create-ticket", methods=["GET", "POST"])
@login_required
def create_ticket():

    if current_user.role != "employee":
        flash("Only employees can create support tickets.")
        return redirect(url_for("agent_dashboard"))

    if request.method == "POST":

        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        category = request.form.get("category", "")
        priority = request.form.get("priority", "Medium")

        if not title or not description or not category:
            flash("Please fill in all required fields.")
            return redirect(url_for("create_ticket"))

        if len(title) > 200:
            flash("Ticket title cannot exceed 200 characters.")
            return redirect(url_for("create_ticket"))

        if category not in ["Hardware", "Software", "Network", "Other"]:
            flash("Invalid ticket category.")
            return redirect(url_for("create_ticket"))

        if priority not in ["Low", "Medium", "High", "Critical"]:
            flash("Invalid priority level.")
            return redirect(url_for("create_ticket"))

        try:
            new_ticket = Ticket(
                title=title,
                description=description,
                category=category,
                priority=priority,
                status="Open",
                employee_id=current_user.id
            )

            db.session.add(new_ticket)
            db.session.commit()

        except SQLAlchemyError:
            db.session.rollback()
            flash("Ticket could not be created. Please try again.")
            return redirect(url_for("create_ticket"))

        flash("Your support ticket has been submitted successfully!")
        return redirect(url_for("dashboard"))

    return render_template("create_ticket.html")


# -----------------------------------------
# EMPLOYEE DASHBOARD
# -----------------------------------------

@app.route("/dashboard")
@login_required
def dashboard():

    if current_user.role == "agent":
        return redirect(url_for("agent_dashboard"))

    tickets = Ticket.query.filter_by(
        employee_id=current_user.id
    ).all()

    total_tickets = len(tickets)

    open_tickets = sum(
        1 for ticket in tickets
        if ticket.status == "Open"
    )

    in_progress_tickets = sum(
        1 for ticket in tickets
        if ticket.status == "In Progress"
    )

    resolved_tickets = sum(
        1 for ticket in tickets
        if ticket.status in ["Resolved", "Closed"]
    )

    return render_template(
        "dashboard.html",
        user=current_user,
        total_tickets=total_tickets,
        open_tickets=open_tickets,
        in_progress_tickets=in_progress_tickets,
        resolved_tickets=resolved_tickets
    )


# -----------------------------------------
# AGENT DASHBOARD
# -----------------------------------------

@app.route("/agent-dashboard")
@login_required
def agent_dashboard():

    if current_user.role != "agent":
        flash("Access denied. Support agents only.")
        return redirect(url_for("dashboard"))

    tickets = Ticket.query.order_by(
        Ticket.created_at.desc()
    ).all()

    total_tickets = len(tickets)

    open_tickets = sum(
        1 for ticket in tickets
        if ticket.status == "Open"
    )

    in_progress_tickets = sum(
        1 for ticket in tickets
        if ticket.status == "In Progress"
    )

    resolved_tickets = sum(
        1 for ticket in tickets
        if ticket.status in ["Resolved", "Closed"]
    )

    return render_template(
        "agent_dashboard.html",
        user=current_user,
        tickets=tickets,
        total_tickets=total_tickets,
        open_tickets=open_tickets,
        in_progress_tickets=in_progress_tickets,
        resolved_tickets=resolved_tickets
    )


# -----------------------------------------
# AGENT TICKET ASSIGNMENT AND STATUS UPDATE
# -----------------------------------------

@app.route("/agent/ticket/<int:ticket_id>/update", methods=["POST"])
@login_required
def update_ticket(ticket_id):

    if current_user.role != "agent":
        flash("Access denied. Support agents only.")
        return redirect(url_for("dashboard"))

    ticket = db.session.get(Ticket, ticket_id)

    if not ticket:
        flash("Ticket not found.")
        return redirect(url_for("agent_dashboard"))

    action = request.form.get("action")

    if action == "assign":

        ticket.assigned_agent_id = current_user.id
        flash("Ticket assigned to you successfully!")

    elif action == "status":

        new_status = request.form.get("status")

        allowed_statuses = [
            "Open",
            "In Progress",
            "Resolved",
            "Closed"
        ]

        if new_status not in allowed_statuses:
            flash("Invalid ticket status.")
            return redirect(url_for("agent_dashboard"))

        ticket.status = new_status
        flash("Ticket status updated successfully!")

    else:
        flash("Invalid action.")
        return redirect(url_for("agent_dashboard"))

    try:
        db.session.commit()

    except SQLAlchemyError:
        db.session.rollback()
        flash("Ticket update failed. Please try again.")

    return redirect(url_for("agent_dashboard"))


# -----------------------------------------
# EMPLOYEE MY TICKETS
# -----------------------------------------

@app.route("/my-tickets")
@login_required
def my_tickets():

    if current_user.role != "employee":
        flash("This page is available to employees only.")
        return redirect(url_for("agent_dashboard"))

    tickets = Ticket.query.filter_by(
        employee_id=current_user.id
    ).order_by(Ticket.created_at.desc()).all()

    return render_template(
        "my_tickets.html",
        tickets=tickets
    )


# -----------------------------------------
# TICKET DETAILS AND COMMENTS
# -----------------------------------------

@app.route("/ticket/<int:ticket_id>", methods=["GET", "POST"])
@login_required
def ticket_details(ticket_id):

    ticket = db.session.get(Ticket, ticket_id)

    if not ticket:
        return "Ticket not found", 404

    is_employee_owner = ticket.employee_id == current_user.id
    is_agent = current_user.role == "agent"

    if not is_employee_owner and not is_agent:
        flash("You are not authorized to view this ticket.")
        return redirect(url_for("dashboard"))

    if request.method == "POST":

        message = request.form.get("message", "").strip()

        if not message:
            flash("Please enter a comment before submitting.")
            return redirect(
                url_for("ticket_details", ticket_id=ticket.id)
            )

        if len(message) > 5000:
            flash("Comment cannot exceed 5000 characters.")
            return redirect(
                url_for("ticket_details", ticket_id=ticket.id)
            )

        try:
            new_comment = TicketComment(
                message=message,
                ticket_id=ticket.id,
                user_id=current_user.id
            )

            db.session.add(new_comment)
            db.session.commit()

        except SQLAlchemyError:
            db.session.rollback()
            flash("Comment could not be saved. Please try again.")
            return redirect(
                url_for("ticket_details", ticket_id=ticket.id)
            )

        flash("Your comment has been added successfully!")
        return redirect(
            url_for("ticket_details", ticket_id=ticket.id)
        )

    comments = TicketComment.query.filter_by(
        ticket_id=ticket.id
    ).order_by(TicketComment.created_at.asc()).all()

    return render_template(
        "ticket_details.html",
        ticket=ticket,
        comments=comments
    )


# -----------------------------------------
# EMPLOYEE AND AGENT PROFILE
# -----------------------------------------

@app.route("/profile")
@login_required
def profile():
    return render_template("profile.html")


# -----------------------------------------
# SECURE LOGOUT (POST ONLY)
# -----------------------------------------

@app.route("/logout", methods=["POST"])
@login_required
def logout():

    previous_role = current_user.role

    logout_user()

    flash("You have been logged out successfully.")

    if previous_role == "agent":
        return redirect(url_for("agent_login"))

    return redirect(url_for("employee_login"))


# -----------------------------------------
# RUN APPLICATION
# -----------------------------------------

if __name__ == "__main__":

    with app.app_context():
        db.create_all()

    app.run(debug=app.config["DEBUG"])
