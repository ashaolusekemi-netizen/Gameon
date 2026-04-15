from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class User(db.Model):
    __tablename__ = 'users'
    id               = db.Column(db.Integer, primary_key=True)
    username         = db.Column(db.String(40), unique=True, nullable=False)
    email            = db.Column(db.String(120), unique=True, nullable=False)
    password         = db.Column(db.String(256), nullable=False)
    bio              = db.Column(db.Text, default='')
    subscriber_count = db.Column(db.Integer, default=0)
    created_at       = db.Column(db.DateTime, default=datetime.utcnow)

    videos        = db.relationship('Video',        backref='author',     lazy=True)
    comments      = db.relationship('Comment',      backref='author',     lazy=True)
    likes         = db.relationship('Like',         backref='user',       lazy=True)
    subscriptions = db.relationship('Subscription', foreign_keys='Subscription.subscriber_id',
                                    backref='subscriber', lazy=True)

class Video(db.Model):
    __tablename__ = 'videos'
    id          = db.Column(db.String(16), primary_key=True)
    title       = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, default='')
    category    = db.Column(db.String(50), default='General')
    filename    = db.Column(db.String(256), nullable=False)
    thumbnail   = db.Column(db.String(256), nullable=True)
    is_public   = db.Column(db.Boolean, default=True)
    view_count  = db.Column(db.Integer, default=0)
    like_count  = db.Column(db.Integer, default=0)
    user_id     = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    created_at  = db.Column(db.DateTime, default=datetime.utcnow)

    comments = db.relationship('Comment', backref='video', lazy=True, cascade='all, delete-orphan')
    likes    = db.relationship('Like',    backref='video', lazy=True, cascade='all, delete-orphan')
    views    = db.relationship('View',    backref='video', lazy=True, cascade='all, delete-orphan')

class Comment(db.Model):
    __tablename__ = 'comments'
    id         = db.Column(db.Integer, primary_key=True)
    text       = db.Column(db.Text, nullable=False)
    user_id    = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    video_id   = db.Column(db.String(16), db.ForeignKey('videos.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Like(db.Model):
    __tablename__ = 'likes'
    id       = db.Column(db.Integer, primary_key=True)
    user_id  = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    video_id = db.Column(db.String(16), db.ForeignKey('videos.id'), nullable=False)
    __table_args__ = (db.UniqueConstraint('user_id', 'video_id'),)

class Subscription(db.Model):
    __tablename__ = 'subscriptions'
    id            = db.Column(db.Integer, primary_key=True)
    subscriber_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    channel_id    = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    __table_args__ = (db.UniqueConstraint('subscriber_id', 'channel_id'),)

class View(db.Model):
    __tablename__ = 'video_views'
    id         = db.Column(db.Integer, primary_key=True)
    video_id   = db.Column(db.String(16), db.ForeignKey('videos.id'), nullable=False)
    ip         = db.Column(db.String(60))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
