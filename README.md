# Hotel Management System

A full-stack Hotel Management System — FastAPI + MySQL backend, plain HTML/CSS/JavaScript frontend (Fetch API, no page reloads).

## Features
- **Guests**: add, view, search by name, update, delete
- **Rooms**: add, view, search by type, update, delete, view available rooms
- **Bookings**: book a room, view all, search by guest name, update, cancel
- Booking automatically calculates total price from nights × room rate, and keeps room `status` (available/occupied) in sync with bookings.

## Tech Stack
Python 3.10+, FastAPI, SQLAlchemy, MySQL (PyMySQL driver), HTML/CSS/JavaScript.

## Project Structure
```
hotel-management-system/
├── app/
│   ├── main.py            # FastAPI app entrypoint, mounts frontend + routers
│   ├── database.py        # SQLAlchemy engine/session config
│   ├── models.py          # ORM models (Guest, Room, Booking)
│   ├── schemas.py         # Pydantic request/response schemas
│   └── routers/
│       ├── guests.py
│       ├── rooms.py
│       └── bookings.py
├── frontend/
│   ├── index.html          # Dashboard
│   ├── guests.html
│   ├── rooms.html
│   ├── bookings.html
│   ├── css/style.css
│   └── js/
│       ├── common.js       # shared fetch helper, messages, nav toggle
│       ├── guests.js
│       ├── rooms.js
│       └── bookings.js
├── schema.sql               # MySQL schema (optional — tables also auto-create)
├── requirements.txt
├── .env.example
└── README.md
```

## Setup

### 1. Create a MySQL database
Either run the provided schema:
```bash
mysql -u root -p < schema.sql
```
or just create an empty database — the app will auto-create tables on startup:
```sql
CREATE DATABASE hotel_management;
```

### 2. Configure environment variables
```bash
cp .env.example .env
# edit .env with your MySQL host/user/password
```

### 3. Install dependencies
```bash
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 4. Run the app
```bash
uvicorn app.main:app --reload
```
Then open **http://127.0.0.1:8000** in your browser — this serves the frontend directly.
The API itself lives under **http://127.0.0.1:8000/api/...**, and interactive API docs are at **http://127.0.0.1:8000/docs**.

## Notes
- The frontend is served by FastAPI itself (`StaticFiles` mounted at `/`), so there are no CORS issues — everything runs on one origin.
- Cancelling a booking sets its status to `cancelled` and frees the room rather than hard-deleting the booking record, so booking history is preserved.
- All CRUD interactions happen via `fetch()` calls in `frontend/js/*.js` — no page reloads anywhere.
