import json
import psycopg2
from psycopg2 import sql
import getpass
import sys

def load_config(config_file='config.json'):
    try:
        with open(config_file, 'r') as f:
            config = json.load(f)
            
        required_fields = ['host', 'port', 'database', 'ssl_mode']
        for field in required_fields:
            if field not in config:
                raise ValueError(f"Отсутствует обязательное поле: {field}")
                
        return config
    except FileNotFoundError:
        print(f"Файл конфигурации {config_file} не найден")
        sys.exit(1)
    except json.JSONDecodeError:
        print(f"Ошибка в формате файла {config_file}")
        sys.exit(1)
    except ValueError as e:
        print(f"Ошибка конфигурации: {e}")
        sys.exit(1)

def get_user_credentials():
    username = input("Введите имя пользователя: ").strip()
    password = getpass.getpass("Введите пароль: ").strip()
    return username, password

def create_connection(config, username, password):
    try:
        connection = psycopg2.connect(
            host=config['host'],
            port=config['port'],
            database=config['database'],
            user=username,
            password=password,
            sslmode=config['ssl_mode']
        )
        return connection
    except psycopg2.Error as e:
        print(f"Ошибка подключения к БД: {e}")
        return None

def execute_version_query(connection):
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT version();")
            result = cursor.fetchone()
            print(f"Версия PostgreSQL: {result[0]}")
            return True
    except psycopg2.Error as e:
        print(f"Ошибка выполнения запроса: {e}")
        return False

def main():
    
    config = load_config()
    
    username, password = get_user_credentials()
    
    connection = create_connection(config, username, password)
    if not connection:
        return
    
    try:
        success = execute_version_query(connection)
    finally:
        connection.close()

if __name__ == "__main__":
    main()
