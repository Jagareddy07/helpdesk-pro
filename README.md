# HelpDesk Pro – IT Helpdesk & Ticket Management System

A web-based IT Helpdesk and Ticket Management System built using Python Flask. It helps employees raise technical support requests and allows support agents to manage, assign, track, and resolve tickets through a centralized platform.

## Features

### Employee Module
- Employee registration and login
- Secure authentication
- Create support tickets
- View submitted tickets
- Track ticket status and priority
- View ticket details and comments
- Manage profile information

### Support Agent Module
- Support agent registration and login
- Agent dashboard
- View employee support tickets
- Assign and manage tickets
- Update ticket status
- Communicate with employees through comments

### Security
- CSRF protection using Flask-WTF
- Password hashing
- Login-required access control
- Role-based access for employees and agents
- Protected logout functionality

## Technologies Used

- **Backend:** Python, Flask
- **Database:** SQLite, Flask-SQLAlchemy
- **Authentication:** Flask-Login
- **Security:** Flask-WTF
- **Frontend:** HTML, CSS, JavaScript
- **Version Control:** Git and GitHub

## Project Structure

```text
it-helpdesk/
│
├── app.py
├── models.py
├── requirements.txt
├── .gitignore
│
├── static/
│   └── css/
│       └── style.css
│
└── templates/
    ├── index.html
    ├── register.html
    ├── login.html
    ├── dashboard.html
    ├── agent_dashboard.html
    ├── create_ticket.html
    ├── my_tickets.html
    ├── profile.html
    └── ticket_details.html
```

## Installation and Setup

1. Clone the repository:

```bash
git clone https://github.com/Jagareddy07/helpdesk-pro.git
```

2. Navigate into the project folder:

```bash
cd helpdesk-pro
```

3. Create a virtual environment:

```bash
python -m venv .venv
```

4. Activate the virtual environment on Windows:

```powershell
.venv\Scripts\activate
```

5. Install dependencies:

```bash
pip install -r requirements.txt
```

6. Run the application:

```bash
python app.py
```

7. Open your browser and visit:

```text
http://127.0.0.1:5000/
```

## Testing

The application has been manually tested for:

- Employee registration and login
- Support agent login
- Ticket creation and tracking
- Ticket assignment and status updates
- Ticket comments
- Profile access
- Authentication and logout protection

## Future Enhancements

- Email notifications
- Advanced ticket search and filtering
- Admin management dashboard
- Ticket analytics and reporting
- Production deployment

## Author

**Jaga Reddy**

GitHub: https://github.com/Jagareddy07