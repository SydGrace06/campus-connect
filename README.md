
# Campus Connect

Campus Connect is a campus event finder designed to help Grove City College students discover, save, and RSVP to campus events. The application combines an interactive campus map with searchable event listings and administrative event management.

## Features

### Students
- Browse upcoming campus events.
- Search events by name.
- Filter events by category and date range.
- Sort upcoming events.
- View event locations on an interactive campus map.
- Favorite events and view them on a dedicated Favorites page.
- RSVP to events and manage registrations on the My RSVPs page.
- Register and log in to a personal account.

### Administrators
- Create, edit, and delete campus events.
- View student RSVPs.
- Access protected administrative routes and functionality.
- Manage event information stored in the database.

## Technology Stack

- **Frontend:** HTML, CSS, Bootstrap, and TypeScript
- **Backend:** Python and Flask
- **Database ORM:** SQLAlchemy
- **Mapping:** Leaflet with OpenStreetMap
- **Templating:** Jinja
- **Data Validation:** Zod
- **API Communication:** Fetch API
- **Version Control:** Git and GitHub

## Setup Instructions

### 1. Clone the repository

```bash
git clone https://github.com/YOUR-USERNAME/campus-connect.git
cd campus-connect
```

Replace `YOUR-USERNAME` with the GitHub username or organization that owns the repository.

### 2. Create a Python virtual environment

Make sure Python 3 and the `venv` package are installed.

```bash
python3 -m venv .venv
```

### 3. Activate the virtual environment

On Linux or WSL:

```bash
source .venv/bin/activate
```

On Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### 4. Install Python dependencies

```bash
python -m pip install -r requirements.txt
```

### 5. Install frontend dependencies

Make sure Node.js and npm are installed.

```bash
npm install
```

Compile the TypeScript files using the project's configured TypeScript build command.

```bash
tsc
npm run build
```

### 6. Initialize and populate the database

Initialize the database according to the application's configuration before running the seed scripts.

The project includes the following scripts for populating the database:

- `seed_locations.py` — Campus buildings and geographic coordinates.
- `seed_clubs.py` — Campus clubs and organizations.
- `seed_events.py` — Sample campus events.
- `seed_admin.py` — Administrator account setup.

Administrator accounts are created separately to prevent regular users from registering with administrative privileges.

### 7. Run the application

```bash
flask run
```

Open the local URL printed in your terminal, usually:

http://127.0.0.1:5000


## Contributors

- Sydney Goettel
- Alissa Hoover
- Veronica Rine
