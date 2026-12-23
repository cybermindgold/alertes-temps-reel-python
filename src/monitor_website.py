import time
import requests
from logger import loger
from alerter import AlertManager

class WebsiteMonitor:

    # Initialisation
    def __init__(self, url, alert_manager: AlertManager, timeout=5, check_interval=30):
        self.url = url
        self.alerts = alert_manager
        self.timeout = timeout
        self.check_interval = check_interval
        self.last_status = None
        self.running = True

    # Vérification du site web

    def check_website(self):
        source = "WebsiteMonitor"
        loger.info(f"Vérification du site : {self.url}")
        try:
            start_time = time.time()
            response = requests.get(self.url, timeout=self.timeout)
            response_time = time.time() - start_time

            if response.status_code == 200:
                loger.info(f"{self.url} UP - {response_time:.2f}s")
                if self.last_status == "DOWN":
                    self.alerts.alert_info(
                        message=f"{self.url} est de nouveau UP ({response_time:.2f}s)",
                        source=source
                    )
                self.last_status = "UP"
            else:
                loger.warning(f"{self.url} réponse anormale : {response.status_code}")
                self.alerts.alert_warning(
                    message=f"{self.url} répond avec le code {response.status_code}",
                    source=source
                )
                self.last_status = "DOWN"

        except requests.exceptions.RequestException as e:
            loger.error(f"{self.url} DOWN - erreur : {e}")
            if self.last_status != "DOWN":
                self.alerts.alert_error(
                    message=f"{self.url} est DOWN : {e}",
                    source=source
                )
            self.last_status = "DOWN"

    # BOUCLE PRINCIPALE

    def run(self):
        source = "WebsiteMonitor"
        loger.info(f"Démarrage du monitoring du site {self.url}")
        self.alerts.alert_info(
            message=f"Monitoring démarré - {self.url}",
            source=source
        )

        try:
            while self.running:
                self.check_website()
                time.sleep(self.check_interval)
        except KeyboardInterrupt:
            loger.info("Arrêt du monitoring demandé par l'utilisateur")

        self.alerts.alert_info(
            message=f"Monitoring du site {self.url} arrêté par l'utilisateur",
            source=source
        )



