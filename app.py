import os
import uuid
import json
from datetime import datetime
from functools import wraps
from flask import (Flask, render_template, request, redirect, url_for,
                   session, jsonify, flash, send_from_directory)
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from database import db, User, Video, Comment, Like, Subscription, View

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'viewtube-secret-dev-key-2026')

# ─── Config ───────────────────────────────────────────────────────────────────
UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), 'static', 'uploads')
ALLOWED_VIDEO = {'mp4', 'webm', 'ogg', 'mov', 'avi'}
ALLOWED_IMAGE = {'jpg', 'jpeg', 'png', 'gif', 'webp'}
MAX_VIDEO_MB  = 200
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///viewtube.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['MAX_CONTENT_LENGTH'] = MAX_VIDEO_MB * 1024 * 1024
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

db.init_app(app)

# ─── Helpers ──────────────────────────────────────────────────────────────────
def allowed_video(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_VIDEO

def allowed_image(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_IMAGE

def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in first.', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated

def current_user():
    if 'user_id' in session:
        return User.query.get(session['user_id'])
    return None

def format_count(n):
    if n >= 1_000_000:
        return f'{n/1_000_000:.1f}M'
    if n >= 1_000:
        return f'{n/1_000:.1f}K'
    return str(n)

def time_ago(dt):
    diff = datetime.utcnow() - dt
    s = diff.total_seconds()
    if s < 60:       return 'just now'
    if s < 3600:     return f'{int(s//60)}m ago'
    if s < 86400:    return f'{int(s//3600)}h ago'
    if s < 604800:   return f'{int(s//86400)}d ago'
    if s < 2592000:  return f'{int(s//604800)}w ago'
    if s < 31536000: return f'{int(s//2592000)}mo ago'
    return f'{int(s//31536000)}y ago'

app.jinja_env.filters['format_count'] = format_count
app.jinja_env.filters['time_ago'] = time_ago

# ─── Routes ───────────────────────────────────────────────────────────────────

@app.route('/')
def index():
    q = request.args.get('q', '').strip()
    category = request.args.get('cat', '')
    query = Video.query.filter_by(is_public=True)
    if q:
        query = query.filter(
            (Video.title.ilike(f'%{q}%')) |
            (Video.description.ilike(f'%{q}%'))
        )
    if category and category != 'All':
        query = query.filter_by(category=category)
    videos = query.order_by(Video.created_at.desc()).limit(40).all()
    categories = ['All','Gaming','Music','Tech','Science','Cooking','Travel','Vlogs','Film','Comedy','Sports','Education']
    user = current_user()
    return render_template('index.html', videos=videos, categories=categories,
                           selected_cat=category, q=q, user=user)

@app.route('/watch/<video_id>')
def watch(video_id):
    video = Video.query.get_or_404(video_id)
    user  = current_user()
    # Record view
    if not View.query.filter_by(video_id=video_id,
                                 ip=request.remote_addr).first():
        db.session.add(View(video_id=video_id, ip=request.remote_addr))
        video.view_count += 1
        db.session.commit()
    comments = Comment.query.filter_by(video_id=video_id)\
                            .order_by(Comment.created_at.desc()).all()
    liked = False
    subscribed = False
    if user:
        liked = Like.query.filter_by(user_id=user.id, video_id=video_id).first() is not None
        subscribed = Subscription.query.filter_by(subscriber_id=user.id,
                                                   channel_id=video.user_id).first() is not None
    related = Video.query.filter(Video.id != video_id, Video.is_public==True)\
                         .order_by(Video.view_count.desc()).limit(10).all()
    return render_template('watch.html', video=video, comments=comments,
                           liked=liked, subscribed=subscribed,
                           related=related, user=user)

@app.route('/upload', methods=['GET', 'POST'])
@login_required
def upload():
    user = current_user()
    if request.method == 'POST':
        title       = request.form.get('title', '').strip()
        description = request.form.get('description', '').strip()
        category    = request.form.get('category', 'General')
        is_public   = request.form.get('visibility') != 'private'
        video_file  = request.files.get('video')
        thumb_file  = request.files.get('thumbnail')

        if not title or not video_file or not allowed_video(video_file.filename):
            flash('Please provide a title and a valid video file.', 'error')
            return redirect(url_for('upload'))

        vid_ext  = video_file.filename.rsplit('.', 1)[1].lower()
        vid_name = f"{uuid.uuid4()}.{vid_ext}"
        video_file.save(os.path.join(UPLOAD_FOLDER, vid_name))

        thumb_name = None
        if thumb_file and thumb_file.filename and allowed_image(thumb_file.filename):
            t_ext = thumb_file.filename.rsplit('.', 1)[1].lower()
            thumb_name = f"thumb_{uuid.uuid4()}.{t_ext}"
            thumb_file.save(os.path.join(UPLOAD_FOLDER, thumb_name))

        video_id = str(uuid.uuid4())[:8]
        v = Video(id=video_id, title=title, description=description,
                  category=category, is_public=is_public,
                  filename=vid_name, thumbnail=thumb_name,
                  user_id=user.id)
        db.session.add(v)
        db.session.commit()
        flash('Video uploaded successfully! 🎉', 'success')
        return redirect(url_for('watch', video_id=video_id))

    categories = ['Gaming','Music','Tech','Science','Cooking','Travel','Vlogs','Film','Comedy','Sports','Education','General']
    return render_template('upload.html', user=user, categories=categories)

@app.route('/channel/<int:user_id>')
def channel(user_id):
    owner = User.query.get_or_404(user_id)
    user  = current_user()
    videos = Video.query.filter_by(user_id=user_id, is_public=True)\
                        .order_by(Video.created_at.desc()).all()
    subscribed = False
    if user:
        subscribed = Subscription.query.filter_by(subscriber_id=user.id,
                                                   channel_id=user_id).first() is not None
    sub_count = Subscription.query.filter_by(channel_id=user_id).count()
    return render_template('channel.html', owner=owner, videos=videos,
                           subscribed=subscribed, sub_count=sub_count, user=user)

# ─── Auth ─────────────────────────────────────────────────────────────────────

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        username = request.form['username'].strip()
        email    = request.form['email'].strip().lower()
        password = request.form['password']
        if User.query.filter_by(username=username).first():
            flash('Username already taken.', 'error')
            return redirect(url_for('signup'))
        if User.query.filter_by(email=email).first():
            flash('Email already registered.', 'error')
            return redirect(url_for('signup'))
        user = User(username=username, email=email,
                    password=generate_password_hash(password))
        db.session.add(user)
        db.session.commit()
        session['user_id'] = user.id
        flash(f'Welcome to ViewTube, {username}! 🎬', 'success')
        return redirect(url_for('index'))
    return render_template('signup.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        identifier = request.form['identifier'].strip()
        password   = request.form['password']
        user = User.query.filter(
            (User.email == identifier.lower()) | (User.username == identifier)
        ).first()
        if user and check_password_hash(user.password, password):
            session['user_id'] = user.id
            flash(f'Welcome back, {user.username}! 👋', 'success')
            return redirect(url_for('index'))
        flash('Invalid username/email or password.', 'error')
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

# ─── API endpoints (AJAX) ─────────────────────────────────────────────────────

@app.route('/api/like/<video_id>', methods=['POST'])
@login_required
def toggle_like(video_id):
    user  = current_user()
    video = Video.query.get_or_404(video_id)
    existing = Like.query.filter_by(user_id=user.id, video_id=video_id).first()
    if existing:
        db.session.delete(existing)
        video.like_count = max(0, video.like_count - 1)
        liked = False
    else:
        db.session.add(Like(user_id=user.id, video_id=video_id))
        video.like_count += 1
        liked = True
    db.session.commit()
    return jsonify({'liked': liked, 'count': format_count(video.like_count)})

@app.route('/api/subscribe/<int:channel_id>', methods=['POST'])
@login_required
def toggle_subscribe(channel_id):
    user = current_user()
    if user.id == channel_id:
        return jsonify({'error': 'Cannot subscribe to yourself'}), 400
    existing = Subscription.query.filter_by(subscriber_id=user.id,
                                             channel_id=channel_id).first()
    owner = User.query.get_or_404(channel_id)
    if existing:
        db.session.delete(existing)
        owner.subscriber_count = max(0, owner.subscriber_count - 1)
        subscribed = False
    else:
        db.session.add(Subscription(subscriber_id=user.id, channel_id=channel_id))
        owner.subscriber_count += 1
        subscribed = True
    db.session.commit()
    return jsonify({'subscribed': subscribed,
                    'count': format_count(owner.subscriber_count)})

@app.route('/api/comment/<video_id>', methods=['POST'])
@login_required
def add_comment(video_id):
    user    = current_user()
    text    = request.json.get('text', '').strip()
    if not text:
        return jsonify({'error': 'Empty comment'}), 400
    comment = Comment(text=text, user_id=user.id, video_id=video_id)
    db.session.add(comment)
    db.session.commit()
    return jsonify({
        'id': comment.id,
        'text': comment.text,
        'username': user.username,
        'avatar': user.username[0].upper(),
        'time': 'just now'
    })

@app.route('/api/delete_comment/<int:comment_id>', methods=['DELETE'])
@login_required
def delete_comment(comment_id):
    user    = current_user()
    comment = Comment.query.get_or_404(comment_id)
    if comment.user_id != user.id:
        return jsonify({'error': 'Unauthorized'}), 403
    db.session.delete(comment)
    db.session.commit()
    return jsonify({'deleted': True})

@app.route('/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory(UPLOAD_FOLDER, filename)

# ─── Init ─────────────────────────────────────────────────────────────────────

with app.app_context():
    db.create_all()

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)
