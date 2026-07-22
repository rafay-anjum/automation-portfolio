# Online Book Store — Full-Stack Web Application

University project for the Web Application Development course.


---

## What It Does

A full-stack bookstore where users can browse a catalogue of 10 classic novels, search and filter by genre or author, view book details, and manage a shopping cart. Admins have a separate panel to add, edit, and delete books including cover images.

---

## How to Run

**Requirements:** Python 3.8+

```bash
# Terminal 1 — API
cd backend
pip install flask flask-cors
python app.py

# Terminal 2 — Frontend
cd frontend
python -m http.server 5500
```

Open `http://localhost:5500/index.html`

Default admin: `admin@bookstore.com` / `admin123`

---

## Stack

| Layer | Technology |
|---|---|
| Backend API | Python Flask, Flask-CORS |
| Database | SQLite (auto-created on first run) |
| Auth | SHA-256 password hashing |
| Frontend | HTML, CSS, JavaScript, jQuery, Bootstrap |
| Image storage | Server-side file system, base64 upload |

---

## API Endpoints

| Method | Route | Description |
|---|---|---|
| POST | `/api/register` | User registration |
| POST | `/api/login` | Login, returns user object |
| GET | `/api/books` | List books (supports `?genre=`, `?author=`, `?search=`) |
| GET | `/api/books/<id>` | Single book |
| POST | `/api/books` | Add book (admin) |
| PUT | `/api/books/<id>` | Update book (admin) |
| DELETE | `/api/books/<id>` | Delete book (admin) |
| GET | `/images/<filename>` | Serve book cover image |
