import logging


#  Настройка логирования
def setup_logger():
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        filename='email_del.log',
        filemode='w'
    )

