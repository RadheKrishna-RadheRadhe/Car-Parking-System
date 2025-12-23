# 🚗 Car Parking System (Flask + SQLite)

This project is a **Car Parking System for Malls** built using **Flask (backend)** and **HTML/CSS/JavaScript (frontend)** with **SQLite** as the database.

---

## 📁 Project Structure

```
car-parking-system/
│
├── backend/
│   ├── app.py
│   ├── db.py
│   ├── routes/
│   │   └── api.py
│   └── parking.db
│
├── frontend/
│   ├── index.html
│   ├── dashboard.html
│   ├── css/
│   ├── js/
│
├── README.md
```

---

## 🛠 Prerequisites

- Python 3.9+
- VS Code (recommended)
- pip (Python package manager)

---

## ⚙️ Setup Instructions

### 1. Open Project in VS Code
- Open VS Code
- File → Open Folder
- Select the project folder

### 2. Open Terminal
Press **Ctrl + `**

### 3. Navigate to Backend
```bash
cd backend
```

### 4. (Optional) Create Virtual Environment
```bash
python -m venv venv
```

Activate:

Windows:
```bash
venv\Scripts\activate
```

Linux/Mac:
```bash
source venv/bin/activate
```

### 5. Install Dependencies
```bash
pip install flask flask-cors
```

---

## ▶️ Run the Application

```bash
python app.py
```

Server will start at:
```
http://127.0.0.1:5000/
```

---

## 🌐 Open in Browser

```
http://127.0.0.1:5000/
```

---

## 🗄 Database Details

- SQLite database: `parking.db`
- Auto-created on first run
- Tables:
  - vehicles
  - slots
  - tickets
  - cancellations

---

## 🔌 API Endpoints

| Endpoint | Method | Description |
|--------|--------|-------------|
| /api/get-all-slots | GET | View all slots |
| /api/generate-ticket | POST | Generate movie ticket |
| /api/get-tickets | GET | View tickets |
| /api/revoke-ticket | POST | Revoke ticket |
| /api/cancel | POST | Cancel parking |

---

## 👨‍💻 Author
Shailendra Kumar
