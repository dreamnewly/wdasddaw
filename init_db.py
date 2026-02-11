"""
Скрипт для инициализации базы данных с тестовыми пользователями
Запустите этот файл для создания нескольких тестовых аккаунтов
"""

from app import app, db
from models import User, Profile
from werkzeug.security import generate_password_hash

def init_db():
    """Инициализация базы данных"""
    with app.app_context():
        # Создание всех таблиц
        db.create_all()
        print("✅ Таблицы базы данных созданы")
        
        # Проверка существующих пользователей
        if User.query.count() > 0:
            print("⚠️  База данных уже содержит пользователей")
            response = input("Хотите очистить базу и создать тестовых пользователей? (yes/no): ")
            if response.lower() != 'yes':
                print("Отменено")
                return
            
            # Очистка базы
            db.drop_all()
            db.create_all()
            print("🗑️  База данных очищена")

def create_test_users():
    """Создание тестовых пользователей"""
    with app.app_context():
        test_users = [
            {
                'email': 'alice@example.com',
                'password': 'password123',
                'name': 'Алиса',
                'age': 25,
                'city': 'Алматы',
                'gender': 'female',
                'bio': 'Люблю путешествия и фотографию',
                'interests': 'travel,photography,music'
            },
            {
                'email': 'bob@example.com',
                'password': 'password123',
                'name': 'Боб',
                'age': 28,
                'city': 'Астана',
                'gender': 'male',
                'bio': 'Программист и любитель кофе',
                'interests': 'coding,coffee,gaming'
            },
            {
                'email': 'diana@example.com',
                'password': 'password123',
                'name': 'Диана',
                'age': 23,
                'city': 'Шымкент',
                'gender': 'female',
                'bio': 'Художница и мечтательница',
                'interests': 'art,painting,nature'
            },
            {
                'email': 'erik@example.com',
                'password': 'password123',
                'name': 'Эрик',
                'age': 30,
                'city': 'Алматы',
                'gender': 'male',
                'bio': 'Спортсмен и фитнес-энтузиаст',
                'interests': 'fitness,sports,health'
            },
            {
                'email': 'farida@example.com',
                'password': 'password123',
                'name': 'Фарида',
                'age': 26,
                'city': 'Астана',
                'gender': 'female',
                'bio': 'Любительница книг и музыки',
                'interests': 'reading,music,cinema'
            }
        ]
        
        created_count = 0
        for user_data in test_users:
            # Создание пользователя
            user = User(
                email=user_data['email'],
                password=generate_password_hash(user_data['password'])
            )
            db.session.add(user)
            db.session.flush()
            
            # Создание профиля
            profile = Profile(
                user_id=user.id,
                name=user_data['name'],
                age=user_data['age'],
                city=user_data['city'],
                gender=user_data['gender'],
                bio=user_data['bio'],
                interests=user_data['interests'],
                verified=True,
                online=False
            )
            db.session.add(profile)
            created_count += 1
        
        db.session.commit()
        print(f"✅ Создано {created_count} тестовых пользователей")
        print("\n📝 Тестовые аккаунты:")
        print("=" * 50)
        for user_data in test_users:
            print(f"Email: {user_data['email']}")
            print(f"Пароль: {user_data['password']}")
            print(f"Имя: {user_data['name']}")
            print("-" * 50)

if __name__ == '__main__':
    print("🚀 Инициализация базы данных...")
    print("=" * 50)
    
    init_db()
    
    response = input("\nСоздать тестовых пользователей? (yes/no): ")
    if response.lower() == 'yes':
        create_test_users()
        print("\n✨ Готово! Вы можете войти используя любой из тестовых аккаунтов")
    else:
        print("✅ База данных готова к использованию")
    
    print("\n🌐 Запустите приложение командой: python app.py")
