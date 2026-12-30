

# HelpDesk Pro – IT Helpdesk & Ticket Management System

A web-based IT Helpdesk and Ticket Management System built using Python Flask. It helps employees raise technical support requests and allows support agents to manage, assign, track, and resolve tickets through a centralized platform. Administrators can manage the support system and approve agent registration requests.

## Application Screenshots

### Home Page
![HelpDesk Pro Home Page](screenshots/home.webp)

### Employee Login
![Employee Login](screenshots/employee-login.webp)

### Agent Login
![Agent Login](screenshots/agent-login.webp)

### Employee Dashboard
![Employee Dashboard](screenshots/employee-dashboard.webp)

### Create Support Ticket
![Create Support Ticket](screenshots/create-ticket.webp)

### Agent Dashboard
![Agent Dashboard](screenshots/agent-dashboard.webp)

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
- Support agent registration
- Agent login after administrator approval
- Agent dashboard
- View and filter support tickets
- Assign available tickets
- Update ticket status
- Communicate with employees through comments

### Administrator Module
- Secure administrator login
- Administrator dashboard
- View pending agent registration requests
- Approve or reject agent requests
- Manage agent access through the approval process

### Security
- CSRF protection using Flask-WTF
- Secure password hashing
- Login-required access control
- Role-based access for employees, agents, and administrators
- Administrator approval required for new agents
- Protected ticket access
- POST-based logout functionality
- Environment-based secret key configuration

## Technologies Used

- **Backend:** Python, Flask
- **Database:** SQLite, Flask-SQLAlchemy
- **Authentication:** Flask-Login
- **Security:** Flask-WTF, Werkzeug
- **Frontend:** HTML, CSS, JavaScript
- **Version Control:** Git and GitHub

## Project Structure

```text
it-helpdesk/
│
├── app.py
├── models.py
├── requirements.txt
├── .env
├── .gitignore
│
├── screenshots/
│   ├── home.webp
│   ├── employee-login.webp
│   ├── agent-login.webp
│   ├── employee-dashboard.webp
│   ├── create-ticket.webp
│   └── agent-dashboard.webp
│
├── static/
│   └── css/
│       └── style.css
│
└── templates/
    ├── index.html
    ├── register.html
    ├── agent_register.html
    ├── login.html
    ├── admin_dashboard.html
    ├── dashboard.html
    ├── agent_dashboard.html
    ├── create_ticket.html
    ├── my_tickets.html
    ├── profile.html
    └── ticket_details.html
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/Jagareddy07/helpdesk-pro.git
```

### 2. Navigate into the project folder

```bash
cd helpdesk-pro
```

### 3. Create a virtual environment

```bash
python -m venv .venv
```

### 4. Activate the virtual environment on Windows

```powershell
.venv\Scripts\activate
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Configure environment variables

Create a `.env` file in the project root directory and add:

```env
HELPDESK_SECRET_KEY=your-long-random-key
```

Replace the example value with a long, randomly generated secret key. Do not share it or commit your `.env` file to GitHub.

### 7. Create the administrator account

Run:

```bash
flask --app app create-admin
```

Follow the terminal prompts to enter the administrator username, email, and password.

This command also creates the required database tables.

### 8. Start the application

```bash
python app.py
```

### 9. Open the application

Visit:

```text
http://127.0.0.1:5000/
```

## Agent Registration and Approval

1. A support agent submits a registration request using the Agent Registration page.
2. The new agent account remains pending until approved.
3. The administrator logs in through the Admin Login page.
4. The administrator reviews the pending agent requests.
5. Once approved, the agent can log in and access the Agent Dashboard.

## Testing

The application has been manually tested for:

- Employee registration and login
- Support agent registration and administrator approval
- Administrator login and dashboard
- Ticket creation and tracking
- Ticket assignment and status updates
- Ticket comments
- Ticket filtering
- Profile access
- Authentication and access control
- Protected logout functionality

## Future Enhancements

- Email notifications
- Advanced ticket search
- Ticket analytics and reporting
- Production deployment

## Author

**Jaga Reddy**

GitHub: https://github.com/Jagareddy07

