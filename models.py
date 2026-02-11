from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class User(db.Model):
    """Модель пользователя для авторизации"""
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Связь с профилем (один к одному)
    profile = db.relationship('Profile', backref='user', uselist=False, cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<User {self.email}>'

class Profile(db.Model):
    """Модель профиля пользователя"""
    __tablename__ = 'profiles'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, unique=True)
    
    # Основная информация
    name = db.Column(db.String(100), nullable=False)
    age = db.Column(db.Integer, nullable=False)
    city = db.Column(db.String(100), nullable=False)
    gender = db.Column(db.String(20), nullable=False)
    
    # Дополнительная информация
    bio = db.Column(db.Text, default='')
    interests = db.Column(db.Text, default='')  # JSON строка с интересами
    photo = db.Column(db.Text, default='')  # URL или base64
    
    # Статусы
    verified = db.Column(db.Boolean, default=False)
    online = db.Column(db.Boolean, default=False)
    last_seen = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Дополнительные поля (для расширения функционала)
    premium = db.Column(db.Boolean, default=False)
    likes_count = db.Column(db.Integer, default=0)
    matches_count = db.Column(db.Integer, default=0)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<Profile {self.name}>'
    
    def to_dict(self):
        """Преобразование профиля в словарь для JSON"""
        return {
            'id': self.id,
            'name': self.name,
            'age': self.age,
            'city': self.city,
            'gender': self.gender,
            'bio': self.bio,
            'interests': self.interests,
            'photo': self.photo,
            'verified': self.verified,
            'online': self.online,
            'last_seen': self.last_seen.isoformat() if self.last_seen else None,
            'premium': self.premium,
            'likes_count': self.likes_count,
            'matches_count': self.matches_count
        }
