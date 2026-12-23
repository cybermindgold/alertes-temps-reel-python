import logging
import os

def setup_logger(log_file='logs/backup.log'):
    os.makedirs(os.path.dirname(log_file), exist_ok=True)
    logger = logging.getLogger('backup')
    logger.setLevel(logging.DEBUG)  # Capture tous les niveaux

    if not logger.handlers:
        # Handler fichier
        file_handler = logging.FileHandler(log_file, mode='a')
        file_handler.setLevel(logging.DEBUG)  # On log tout dans le fichier
        formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

        # Handler console (optionnel, pour voir les logs à l'écran)
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.DEBUG)
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)

    return logger
loger = setup_logger()