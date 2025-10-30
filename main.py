import logging
import time
from datetime import datetime

from selenium.common.exceptions import TimeoutException
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys

from logger import setup_logger
from config import get_driver
from config import password


def login_to_email(driver):
    """Авторизация в Mail.ru (ожидается, что email уже подставлен на первой странице)."""
    logging.info('Авторизация на Mail...')
    logging.info('Вводим пароль...')

    try:
        # Ждем, пока поле для ввода пароля станет доступным
        password_field = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.NAME, 'password'))
        )
        # ввод пароля
        password_field.send_keys(password)
        password_field.send_keys(Keys.RETURN)
        logging.info('Пароль введён и отправлен.')

        # пробуем дождаться входа после Enter
        try:
            WebDriverWait(driver, 5).until(EC.url_contains('inbox'))
            logging.info('Вход выполнен успешно (через RETURN).')
            return
        except TimeoutException:
            logging.info('Return не сработал, Пробуем нажать кнопку "Войти" вручную...')

        # Если через RETURN не вошло — нажимаем "Войти"
        try:
            button_login = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable(
                    (By.XPATH, "//button[.//span[contains(normalize-space(), 'Войти')]]"))
            )
            button_login.click()
            logging.info('нажата кнопка входа.')

            # После клика ждём перехода в inbox
            WebDriverWait(driver, 10).until(EC.url_contains('inbox'))
            logging.info('Вход выполнен успешно (через кнопку).')

        except TimeoutException:
            logging.warning('Не удалось найти кнопку "Войти" или войти в почту.')

    except Exception as e:
        logging.error(f'Ошибка при авторизации: {e}')
        raise

def delete_to_email(driver):
    """Функция удаления всех входящих сообщений Mail.ru"""
    try:
        driver.switch_to.default_content()
        logging.info('Переключился в основное окно перед удалением писем!')

        logging.info('--- Проверяем всплывающее окно "Пропустить" ---')
        try:
            skip_button = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable((By.XPATH, "//span[text()='Пропустить']"))
            )
            skip_button.click()
            logging.info(' Клик по "Пропустить" выполнен!')

            time.sleep(2)  # Даем странице обновиться

        except TimeoutException:
            logging.info('Всплывающее окно с "Пропустить" не появилось, продолжаем...')

        logging.info('Проверяем, есть ли другие всплывающие окна, если есть то  закрываем их')
        try:
            popup_close_button = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, '.popup-close'))
            )
            popup_close_button.click()
            logging.info('Закрыто всплывающее окно!')
        except TimeoutException:
            logging.info('Всплывающих окон нет, continue')

        logging.info('Этап выделения/удаления сообщений...')
        try:
            highlight_message = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, '.button2_select-all'))
            )
            highlight_message.click()

            if screenshot:
                logging.info('делаем скриншот выделенных сообщений с датой и временем :)')
                driver.save_screenshot(f"screenshot_{datetime.now():%Y-%m-%d_%H-%M-%S}.png")

            logging.info('Сообщения успешно выделены!')
        except TimeoutException:
            logging.info('Удалять нечего — входящие пусты.')

            return

        logging.info('подсчитываем количество выделенных сообщений')
        try:
            WebDriverWait(driver, 5).until(
                EC.presence_of_all_elements_located((By.CSS_SELECTOR, ".button2__txt"))
            )

            count_element = driver.find_elements(By.CSS_SELECTOR, ".button2__txt")

            # Выбираем элемент с числом
            for el in count_element:
                text = el.text.replace("Удалить ", "").strip()  # Убираем лишние слова
                if text.isdigit():  # Проверяем, содержит ли текст число
                    count_message = int(text)
                    logging.info(f'Количество выделенных сообщений: {count_message}')
                    break
            else:
                logging.error("Не найден элемент с числом.")

        except Exception as e:
            logging.error(f'Ошибка при получении количества сообщений: {e}')
            return

        # Даем странице время обработать выделение
        WebDriverWait(driver, 5).until(
            EC.presence_of_all_elements_located((By.CSS_SELECTOR, '.button2_delete'))
        )

        try:
            delete_button = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, '.button2_delete'))
            )
            delete_button.click()
            logging.info('окно с подтверждением успешно прогрузилось ')
        except TimeoutException:
            logging.error('окно с подтверждением не прогрузилось ')

        # подтверждение удаление сообщений
        try:
            delete_button_true = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, '.button2_fluid'))
            )
            delete_button_true.click()
            logging.info("🗑 Сообщения успешно удалены!")
        except TimeoutException:
            logging.error('Кнопка c подтверждением удаления не найдена!')

    except Exception as e:
        logging.error(f'Ошибка при удалении: {e}')
        raise


# Основной блок программы
if __name__ == '__main__':
    setup_logger()  # подключение логирование
    logging.info(f'Скрипт запущен: {datetime.now()}')
    driver = get_driver(headless=True)  # включение/отключение режима без интерфейса
    screenshot = True # включение скриншота выделенных сообщений

    try:
        login_to_email(driver)
        delete_to_email(driver)
        logging.info('Скрипт завершён успешно.')

    except Exception as e:
        logging.error(f'Ошибка выполнения: {e}')
    finally:
        time.sleep(10)
        if driver:
            driver.quit()
