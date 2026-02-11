from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
import os
from datetime import datetime, timedelta
from models import db, User, Profile

app = Flask(__name__)
app.config['SECRET_KEY'] = os.urandom(24)  # Генерация случайного ключа
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///dating_app.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(days=7)

db.init_app(app)

# Декоратор для проверки авторизации
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('register'))
        return f(*args, **kwargs)
    return decorated_function

# Создание таблиц при первом запуске
with app.app_context():
    db.create_all()

@app.route('/')
def index():
    """Главная страница - редирект в зависимости от авторизации"""
    if 'user_id' in session:
        return redirect(url_for('profile'))
    return redirect(url_for('register'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    """Страница регистрации"""
    # Если уже авторизован, редирект на профиль
    if 'user_id' in session:
        return redirect(url_for('profile'))
    
    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '').strip()
        name = request.form.get('name', '').strip()
        age = request.form.get('age', type=int)
        city = request.form.get('city', '').strip()
        gender = request.form.get('gender', '').strip()
        
        # Валидация
        if not all([email, password, name, age, city, gender]):
            flash('Все поля обязательны для заполнения', 'error')
            return render_template('register.html')
        
        if age < 18:
            flash('Вам должно быть минимум 18 лет', 'error')
            return render_template('register.html')
        
        # Проверка существования пользователя
        if User.query.filter_by(email=email).first():
            flash('Пользователь с таким email уже существует', 'error')
            return render_template('register.html')
        
        # Создание нового пользователя
        hashed_password = generate_password_hash(password)
        new_user = User(email=email, password=hashed_password)
        
        try:
            db.session.add(new_user)
            db.session.flush()  # Получаем ID пользователя
            
            # Создание профиля автоматически
            new_profile = Profile(
                user_id=new_user.id,
                name=name,
                age=age,
                city=city,
                gender=gender,
                bio='',
                interests='',
                photo='',
                verified=False,
                online=True
            )
            
            db.session.add(new_profile)
            db.session.commit()
            
            # Автоматический вход после регистрации
            session.permanent = True
            session['user_id'] = new_user.id
            session['email'] = new_user.email
            
            flash('Регистрация успешна! Добро пожаловать!', 'success')
            return redirect(url_for('profile'))
            
        except Exception as e:
            db.session.rollback()
            flash(f'Ошибка при регистрации: {str(e)}', 'error')
            return render_template('register.html')
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    """Страница входа"""
    if 'user_id' in session:
        return redirect(url_for('profile'))
    
    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '').strip()
        
        user = User.query.filter_by(email=email).first()
        
        if user and check_password_hash(user.password, password):
            session.permanent = True
            session['user_id'] = user.id
            session['email'] = user.email
            
            # Обновление статуса онлайн
            profile = Profile.query.filter_by(user_id=user.id).first()
            if profile:
                profile.online = True
                profile.last_seen = datetime.utcnow()
                db.session.commit()
            
            flash('Вход выполнен успешно!', 'success')
            return redirect(url_for('profile'))
        else:
            flash('Неверный email или пароль', 'error')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    """Выход из аккаунта"""
    user_id = session.get('user_id')
    if user_id:
        profile = Profile.query.filter_by(user_id=user_id).first()
        if profile:
            profile.online = False
            profile.last_seen = datetime.utcnow()
            db.session.commit()
    
    session.clear()
    flash('Вы вышли из аккаунта', 'info')
    return redirect(url_for('register'))

@app.route('/profile')
@login_required
def profile():
    """Главная страница приложения знакомств (доступна только авторизованным)"""
    user_id = session.get('user_id')
    user_profile = Profile.query.filter_by(user_id=user_id).first()
    
    if not user_profile:
        flash('Профиль не найден', 'error')
        return redirect(url_for('logout'))
    
    # Получение всех профилей для просмотра
    all_profiles = Profile.query.filter(Profile.user_id != user_id).all()
    
    return render_template('profile.html', 
                         user_profile=user_profile,
                         all_profiles=all_profiles)

@app.route('/profile/edit', methods=['POST'])
@login_required
def edit_profile():
    """Редактирование профиля"""
    user_id = session.get('user_id')
    user_profile = Profile.query.filter_by(user_id=user_id).first()
    
    if not user_profile:
        return jsonify({'success': False, 'message': 'Профиль не найден'}), 404
    
    # Получение данных из формы
    user_profile.name = request.form.get('name', user_profile.name).strip()
    user_profile.age = request.form.get('age', user_profile.age, type=int)
    user_profile.city = request.form.get('city', user_profile.city).strip()
    user_profile.bio = request.form.get('bio', user_profile.bio).strip()
    user_profile.interests = request.form.get('interests', user_profile.interests).strip()
    
    # Обработка загрузки фото (если нужно)
    photo = request.form.get('photo', '').strip()
    if photo:
        user_profile.photo = photo
    
    try:
        db.session.commit()
        return jsonify({'success': True, 'message': 'Профиль обновлен'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/api/profiles')
@login_required
def get_profiles():
    """API для получения профилей"""
    user_id = session.get('user_id')
    profiles = Profile.query.filter(Profile.user_id != user_id).all()
    
    return jsonify([{
        'id': p.id,
        'name': p.name,
        'age': p.age,
        'city': p.city,
        'bio': p.bio,
        'interests': p.interests,
        'photo': p.photo,
        'verified': p.verified,
        'online': p.online,
        'gender': p.gender
    } for p in profiles])

@app.route('/api/profile/verify', methods=['POST'])
@login_required
def verify_profile():
    """Верификация профиля"""
    user_id = session.get('user_id')
    user_profile = Profile.query.filter_by(user_id=user_id).first()
    
    if user_profile:
        user_profile.verified = True
        db.session.commit()
        return jsonify({'success': True, 'message': 'Профиль верифицирован'})
    
    return jsonify({'success': False, 'message': 'Профиль не найден'}), 404

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
