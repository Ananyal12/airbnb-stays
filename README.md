# Airbnb Stays

A responsive short-stay marketplace prototype built for the full-stack assignment. It includes a photo-forward explore page, search and category filters, listing detail and mock checkout, trips, and host listing CRUD. The UI uses original copy and seeded sample content with Unsplash-hosted imagery.

**Live demo:** [https://airbnb-stays-rho.vercel.app](https://airbnb-stays-rho.vercel.app)

## Stack

- Frontend: Next.js 16, React 19, TypeScript, CSS, Lucide icons
- Backend: FastAPI, SQLAlchemy 2, SQLite
- Database: `backend/stays.db` is generated on first API launch

## Run locally

Requirements: Node.js 20.9+ and Python 3.10+.

```bash
# terminal 1 — frontend
npm install
npm run dev

# terminal 2 — API
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

Visit [http://localhost:3000](http://localhost:3000) for the app and [http://localhost:8000/docs](http://localhost:8000/docs) for the API. The supplied frontend includes a local seeded demo experience so it remains immediately usable without the API. The FastAPI service provides a separate persistent API for listings and bookings.

## API overview

| Method | Path | Purpose |
|---|---|---|
| GET | `/health` | Health check |
| GET | `/listings` | Filter and paginate listings |
| GET | `/listings/{id}` | Listing detail and unavailable dates |
| POST / PUT / DELETE | `/listings[/{id}]` | Host listing CRUD |
| POST | `/listings/{id}/bookings` | Validate capacity, dates, overlap; persist booking |
| GET / DELETE | `/bookings[/{id}]` | List/cancel bookings |

Bookings overlap-check in the database, and listing deletion cascades to associated reservations. The sample checkout is explicitly mocked and does not collect or charge a real card. Browser trips and host listings persist in local storage; API listings and reservations persist in SQLite.

## Data model

`listings` stores stay metadata, capacity, amenities and image URLs. `bookings` references one listing and stores guest name, guest count, arrival/departure dates and a calculated total. A foreign key with cascade deletion preserves referential integrity. SQLite is suitable for a local demo; use a managed PostgreSQL database for a multi-instance production deployment.

## Deploy

Deploy the frontend to Vercel or Netlify and the API to Render or Railway. The frontend runs from bundled sample data and local storage; the API is independently usable for persistent API review. Add the repository to GitHub, import it in your host, set `backend` as the Python service root, and use `uvicorn main:app --host 0.0.0.0 --port $PORT` as the start command.

## Notes

- All listing and host data is sample content.
- Map, profile actions, favorites, notification/payment processing and identity checks are visual/demo interactions.
- No real payment information should be entered; checkout is a front-end demonstration.
- Responsive layouts cover mobile, tablet and desktop widths; dark mode is available from the globe button.
