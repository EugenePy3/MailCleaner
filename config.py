import logging
import os

from dotenv import load_dotenv
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options

from webdriver_manager.chrome import ChromeDriverManager

# Загружаем переменные окружения из .env файла
load_dotenv()

# Получаем email и пароль из .env
email = os.getenv('EMAIL')
password = os.getenv('PASSWORD')
if not email or not password:
    logging.error('Переменные окружения EMAIL и PASSWORD не найдены. Проверьте файл .env.')
    raise SystemExit('Остановлено: отсутствуют переменные окружения.')


def get_driver(headless=False):
    """Создаёт и настраивает экземпляр ChromeDriver"""
    logging.info("Драйвер успешно запущен.")

    # Настройка браузера
    options = Options()
    if headless:
        options.add_argument('--headless=new')
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_argument("--disable-popup-blocking")
    options.add_argument("--disable-infobars")
    options.add_argument("--window-size=1920,1080")  # без него не работает
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')

    # Автоматическая установка подходящего драйвера
    service = Service(ChromeDriverManager().install())

    driver = webdriver.Chrome(service=service, options=options)
    driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")

    logging.info(f"Открываем страницу авторизации с email: {email}")
    driver.get(f'https://account.mail.ru/login?force_password_auth=1&email={email}')

    return driver
