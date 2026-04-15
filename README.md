# 🎬 ViewTube — Full-Stack Video Platform

A fully working YouTube-style web app built with Python (Flask) + JavaScript.

## ✅ Features
- User signup & login (with hashed passwords)
- Upload videos (MP4, WebM, MOV, AVI — up to 200MB)
- Custom thumbnail upload
- Watch videos with HTML5 player
- Like / Unlike videos (live, no page reload)
- Subscribe / Unsubscribe to channels
- Comments — post and delete your own
- Search videos by title/description
- Filter by category
- Channel pages with subscriber counts
- View counts tracked per IP
- Public / Private video visibility

---

## 🚀 How to Deploy FREE on Render.com

### Step 1 — Put your code on GitHub
1. Go to https://github.com and create a free account
2. Click **"New repository"**, name it `viewtube`, click **Create**
3. Upload ALL the files from this folder to the repo (drag & drop works)

### Step 2 — Deploy on Render
1. Go to https://render.com and sign up free
2. Click **"New +"** → **"Web Service"**
3. Connect your GitHub account and select the `viewtube` repo
4. Render will auto-detect the `render.yaml` file
5. Click **"Create Web Service"**
6. Wait ~2 minutes — your site is LIVE! 🎉

Render gives you a free URL like: `https://viewtube-xxxx.onrender.com`

---

## 💻 Run Locally (on your own computer)

### Requirements
- Python 3.10 or newer — download at https://python.org

### Steps
```bash
# 1. Open a terminal in this folder, then:
pip install -r requirements.txt

# 2. Run the app:
python app.py

# 3. Open your browser at:
http://localhost:5000
```

---

## 📁 Project Structure
```
viewtube/
├── app.py              ← Main Python backend (all routes)
├── database.py         ← Database models (User, Video, Comment, Like...)
├── requirements.txt    ← Python packages needed
├── render.yaml         ← Render.com deployment config
├── templates/
│   ├── base.html       ← Shared layout (navbar, sidebar)
│   ├── index.html      ← Homepage with video grid
│   ├── watch.html      ← Video player page
│   ├── upload.html     ← Upload page
│   ├── channel.html    ← Channel/profile page
│   ├── login.html      ← Login page
│   └── signup.html     ← Signup page
└── static/
    └── uploads/        ← Uploaded videos & thumbnails stored here
```

---

## 🛠 Tech Stack
| Layer | Technology |
|-------|-----------|
| Backend | Python + Flask |
| Database | SQLite (auto-created) |
| Frontend | HTML5 + CSS3 + Vanilla JS |
| Video Player | HTML5 `<video>` |
| Auth | Werkzeug password hashing |
| Hosting | Render.com (free tier) |

---

## 📝 Notes for School Project
- The database (`viewtube.db`) is created automatically on first run
- Uploaded files are stored in `static/uploads/`
- On Render's free tier, files reset when the server restarts — for a real production app you'd use cloud storage like AWS S3
- The app uses SQLite which is perfect for a school project

Good luck! 🚀
