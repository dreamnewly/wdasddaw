#!/usr/bin/env python3
"""
Скрипт быстрого запуска EvilCorp Dating App
"""

import os
import sys

def check_dependencies():
    """Проверка установленных зависимостей"""
    try:
        import flask
        import flask_sqlalchemy
        return True
    except ImportError:
        return False

def main():
    print("=" * 60)
    print("🚀 EvilCorp Dating App - Быстрый запуск")
    print("=" * 60)
    print()
    
    # Проверка зависимостей
    print("📦 Проверка зависимостей...")
    if not check_dependencies():
        print("❌ Зависимости не установлены!")
        print("\n💡 Установите зависимости командой:")
        print("   pip install -r requirements.txt")
        print()
        sys.exit(1)
    else:
        print("✅ Все зависимости установлены")
    
    # Проверка базы данных
    print("\n💾 Проверка базы данных...")
    if not os.path.exists('dating_app.db'):
        print("⚠️  База данных не найдена!")
        print("\n💡 Инициализируйте базу данных:")
        print("   python init_db.py")
        print()
        response = input("Создать пустую базу данных сейчас? (yes/no): ")
        if response.lower() == 'yes':
            from app import app, db
            with app.app_context():
                db.create_all()
            print("✅ База данных создана")
        else:
            print("❌ База данных не создана. Запуск невозможен.")
            sys.exit(1)
    else:
        print("✅ База данных найдена")
    
    # Запуск приложения
    print("\n" + "=" * 60)
    print("🌟 Запуск приложения...")
    print("=" * 60)
    print("\n📍 Приложение будет доступно по адресу:")
    print("   http://localhost:5000")
    print("\n💡 Для остановки нажмите Ctrl+C")
    print("\n" + "=" * 60)
    print()
    
    # Импорт и запуск
    from app import app
    app.run(debug=True, host='0.0.0.0', port=5000)

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Приложение остановлено")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Ошибка: {e}")
        sys.exit(1)
