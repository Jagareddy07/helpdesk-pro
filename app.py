
import os
import click

from functools import wraps
from dotenv import load_dotenv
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


# -----------------------------------------
# LOAD ENVIRONMENT VARIABLES
# -----------------------------------------

load_dotenv()

app = Flask(__name__)

secret_key = os.environ.get("HELPDESK_SECRET_KEY")

if not secret_key:
    raise RuntimeError(
        "HELPDESK_SECRET_KEY is missing. Add it to your .env file."
    )

app.config["SECRET_KEY"] = secret_key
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
# ROLE PROTECTION
# -----------------------------------------

def role_required(role):
    def decorator(view_function):

        @login_required
        @wraps(view_function)
        def wrapped_view(*args, **kwargs):

            if current_user.role != role:
                flash("You are not authorized to access this page.")

                if current_user.role == "admin":
                    return redirect(url_for("admin_dashboard"))

                if current_user.role == "agent":
                    return redirect(url_for("agent_dashboard"))

                return redirect(url_for("dashboard"))

            if role == "agent" and not current_user.is_approved:
                logout_user()
                flash("Your agent account is awaiting administrator approval.")
                return redirect(url_for("agent_login"))

            return view_function(*args, **kwargs)

        return wrapped_view

    return decorator


# -----------------------------------------
# ADMINISTRATOR: CREATE ADMIN ACCOUNT
# -----------------------------------------

@app.cli.command("create-admin")
def create_admin():
    """Create an administrator account from the terminal."""

    # Create database tables before creating the administrator.
    with app.app_context():
        db.create_all()

    click.echo("Create a HelpDesk Pro administrator account")

    username = click.prompt("Username").strip()
    email = click.prompt("Email address").strip().lower()

    if not username or not email:
        raise click.ClickException("Username and email are required.")

    if len(username) > 100 or len(email) > 150:
        raise click.ClickException("Username or email is too long.")

    existing_user = User.query.filter(
        (User.username == username) |
        (User.email == email)
    ).first()

    if existing_user:
        raise click.ClickException("Username or email already exists.")

    password = click.prompt(
        "Password",
        hide_input=True,
        confirmation_prompt=True
    )

    if len(password) < 8:
        raise click.ClickException(
            "Password must contain at least 8 characters."
        )

    try:
        admin = User(
            username=username,
            email=email,
            role="admin",
            is_approved=True
        )

        admin.set_password(password)

        db.session.add(admin)
        db.session.commit()

        click.echo(
            f"Administrator '{username}' created successfully."
        )

    except SQLAlchemyError:
        db.session.rollback()
        raise click.ClickException(
            "Administrator account could not be created."
        )


# -----------------------------------------
# HOMEPAGE
# -----------------------------------------

@app.route("/")
def home():
    return render_template("index.html")


# -----------------------------------------
# EMPLOYEE REGISTRATION
# -----------------------------------------

@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        if not username or not email or not password:
            flash("All fields are required.")
            return redirect(url_for("register"))

        if len(username) > 100 or len(email) > 150:
            flash("Username or email is too long.")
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
                role="employee",
                is_approved=True
            )

            new_user.set_password(password)

            db.session.add(new_user)
            db.session.commit()

        except SQLAlchemyError:
            db.session.rollback()
            flash("Registration could not be completed. Please try again.")
            return redirect(url_for("register"))

        flash("Registration successful! You can now log in.")
        return redirect(url_for("employee_login"))

    return render_template("register.html")


# -----------------------------------------
# SUPPORT AGENT REGISTRATION
# -----------------------------------------

@app.route("/agent-register", methods=["GET", "POST"])
def agent_register():

    if request.method == "POST":

        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        if not username or not email or not password:
            flash("All fields are required.")
            return redirect(url_for("agent_register"))

        if len(username) > 100 or len(email) > 150:
            flash("Username or email is too long.")
            return redirect(url_for("agent_register"))

        if password != confirm_password:
            flash("Passwords do not match.")
            return redirect(url_for("agent_register"))

        if len(password) < 8:
            flash("Password must contain at least 8 characters.")
            return redirect(url_for("agent_register"))

        existing_user = User.query.filter(
            (User.username == username) |
            (User.email == email)
        ).first()

        if existing_user:
            flash("Username or email already exists.")
            return redirect(url_for("agent_register"))

        try:
            new_agent = User(
                username=username,
                email=email,
                role="agent",
                is_approved=False
            )

            new_agent.set_password(password)

            db.session.add(new_agent)
            db.session.commit()

        except SQLAlchemyError:
            db.session.rollback()
            flash("Registration could not be completed. Please try again.")
            return redirect(url_for("agent_register"))

        flash(
            "Registration submitted! Please wait for administrator approval."
        )
        return redirect(url_for("agent_login"))

    return render_template("agent_register.html")


# -----------------------------------------
# SHARED LOGIN HANDLER
# -----------------------------------------

def handle_login(expected_role=None):

    if current_user.is_authenticated:

        if expected_role is None:
            if current_user.role == "admin":
                return redirect(url_for("admin_dashboard"))

            if current_user.role == "agent":
                return redirect(url_for("agent_dashboard"))

            return redirect(url_for("dashboard"))

        if current_user.role == expected_role:
            if expected_role == "admin":
                return redirect(url_for("admin_dashboard"))

            if expected_role == "agent":
                if not current_user.is_approved:
                    logout_user()
                    flash("Your account is awaiting administrator approval.")
                    return redirect(url_for("agent_login"))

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

            if user.role == "agent" and not user.is_approved:
                flash(
                    "Your agent account is awaiting administrator approval."
                )
                return redirect(request.url)

            login_user(user)
            flash("Login successful!")

            if user.role == "admin":
                return redirect(url_for("admin_dashboard"))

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


@app.route("/admin-login", methods=["GET", "POST"])
def admin_login():
    return handle_login("admin")


# -----------------------------------------
# ADMIN DASHBOARD
# -----------------------------------------

@app.route("/admin-dashboard")
@role_required("admin")
def admin_dashboard():

    pending_agents = User.query.filter_by(
        role="agent",
        is_approved=False
    ).order_by(User.created_at.asc()).all()

    approved_agents = User.query.filter_by(
        role="agent",
        is_approved=True
    ).order_by(User.created_at.desc()).all()

    return render_template(
        "admin_dashboard.html",
        pending_agents=pending_agents,
        approved_agents=approved_agents
    )


# -----------------------------------------
# ADMIN: APPROVE AGENT
# -----------------------------------------

@app.route("/admin/agent/<int:agent_id>/approve", methods=["POST"])
@role_required("admin")
def approve_agent(agent_id):

    agent = db.session.get(User, agent_id)

    if not agent or agent.role != "agent":
        flash("Agent account not found.")
        return redirect(url_for("admin_dashboard"))

    agent.is_approved = True

    try:
        db.session.commit()
        flash(f"Agent '{agent.username}' approved successfully.")

    except SQLAlchemyError:
        db.session.rollback()
        flash("Agent approval failed. Please try again.")

    return redirect(url_for("admin_dashboard"))


# -----------------------------------------
# ADMIN: REJECT AGENT
# -----------------------------------------

@app.route("/admin/agent/<int:agent_id>/reject", methods=["POST"])
@role_required("admin")
def reject_agent(agent_id):

    agent = db.session.get(User, agent_id)

    if not agent or agent.role != "agent":
        flash("Agent account not found.")
        return redirect(url_for("admin_dashboard"))

    if agent.is_approved:
        flash("Approved agents cannot be rejected from this page.")
        return redirect(url_for("admin_dashboard"))

    try:
        db.session.delete(agent)
        db.session.commit()
        flash("Agent registration request rejected and removed.")

    except SQLAlchemyError:
        db.session.rollback()
        flash("Agent rejection failed. Please try again.")

    return redirect(url_for("admin_dashboard"))


# -----------------------------------------
# CREATE SUPPORT TICKET
# -----------------------------------------

@app.route("/create-ticket", methods=["GET", "POST"])
@login_required
def create_ticket():

    if current_user.role != "employee":
        flash("Only employees can create support tickets.")
        return redirect(url_for("dashboard"))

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

    if current_user.role == "admin":
        return redirect(url_for("admin_dashboard"))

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
# AGENT DASHBOARD WITH TICKET FILTERS
# -----------------------------------------

@app.route("/agent-dashboard")
@role_required("agent")
def agent_dashboard():

    ticket_filter = request.args.get("filter", "all")

    if ticket_filter == "all":
        tickets = Ticket.query.order_by(
            Ticket.created_at.desc()
        ).all()

    elif ticket_filter == "my":
        tickets = Ticket.query.filter_by(
            assigned_agent_id=current_user.id
        ).order_by(Ticket.created_at.desc()).all()

    elif ticket_filter == "unassigned":
        tickets = Ticket.query.filter_by(
            assigned_agent_id=None
        ).order_by(Ticket.created_at.desc()).all()

    else:
        ticket_filter = "all"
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
        resolved_tickets=resolved_tickets,
        ticket_filter=ticket_filter
    )


# -----------------------------------------
# AGENT TICKET ASSIGNMENT AND STATUS UPDATE
# -----------------------------------------

@app.route("/agent/ticket/<int:ticket_id>/update", methods=["POST"])
@role_required("agent")
def update_ticket(ticket_id):

    ticket = db.session.get(Ticket, ticket_id)

    if not ticket:
        flash("Ticket not found.")
        return redirect(url_for("agent_dashboard"))

    action = request.form.get("action")

    if action == "assign":

        if ticket.assigned_agent_id is None:
            ticket.assigned_agent_id = current_user.id

            try:
                db.session.commit()
                flash("Ticket assigned to you successfully!")

            except SQLAlchemyError:
                db.session.rollback()
                flash("Ticket assignment failed. Please try again.")

        elif ticket.assigned_agent_id == current_user.id:
            flash("This ticket is already assigned to you.")

        else:
            assigned_agent = db.session.get(
                User, ticket.assigned_agent_id
            )

            agent_name = (
                assigned_agent.username
                if assigned_agent
                else "another agent"
            )

            flash(
                f"This ticket is already assigned to {agent_name}. "
                "You cannot take it over."
            )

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

        try:
            db.session.commit()
            flash("Ticket status updated successfully!")

        except SQLAlchemyError:
            db.session.rollback()
            flash("Ticket update failed. Please try again.")

    else:
        flash("Invalid action.")

    return redirect(url_for("agent_dashboard"))


# -----------------------------------------
# EMPLOYEE MY TICKETS
# -----------------------------------------

@app.route("/my-tickets")
@login_required
def my_tickets():

    if current_user.role != "employee":
        flash("This page is available to employees only.")
        return redirect(url_for("dashboard"))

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

    is_employee_owner = (
        current_user.role == "employee"
        and ticket.employee_id == current_user.id
    )

    is_agent = (
        current_user.role == "agent"
        and current_user.is_approved
    )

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

    if current_user.role == "admin":
        return redirect(url_for("admin_dashboard"))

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

    if previous_role == "admin":
        return redirect(url_for("admin_login"))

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
