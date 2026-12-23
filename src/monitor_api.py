import time
import requests
from logger import loger
from alerter import AlertManager

class APIMonitor:
    def __init__(self, url, alert_manager: AlertManager, expected_field=None, timeout=5, check_interval=30):
        self.url = url
        self.alerts = alert_manager
        self.expected_field = expected_field
        self.timeout = timeout
        self.check_interval = check_interval
        self.last_status = None
        self.running = True
        self.source = "APIMonitor"

    def check_api(self):
        loger.info(f"Vérification API : {self.url}")
        try:
            start_time = time.time()
            response = requests.get(self.url, timeout=self.timeout)
            response_time = time.time() - start_time

            if response.status_code != 200:
                loger.warning(f"Réponse anormale : {response.status_code}")
                self.alerts.alert_warning(
                    message=f"L'API {self.url} répond avec le code {response.status_code}",
                    source=self.source
                )
                self.last_status = "DOWN"
                return

            # Vérifier le JSON
            try:
                data = response.json()
            except ValueError:
                loger.error("Réponse non JSON")
                self.alerts.alert_error(
                    message=f"L'API {self.url} ne retourne pas de JSON",
                    source=self.source
                )
                self.last_status = "DOWN"
                return

            if self.expected_field and self.expected_field not in data:
                loger.error(f"Champ attendu '{self.expected_field}' manquant")
                self.alerts.alert_error(
                    message=f"L'API {self.url} ne contient pas '{self.expected_field}'",
                    source=self.source
                )
                self.last_status = "DOWN"
                return

            # Tout est OK
            loger.info(f"API {self.url} UP - {response_time:.2f}s")
            if self.last_status == "DOWN":
                self.alerts.alert_info(
                    message=f"L'API {self.url} est de nouveau UP ({response_time:.2f}s)",
                    source=self.source
                )
            self.last_status = "UP"

        except requests.exceptions.RequestException as e:
            loger.error(f"L'API {self.url} DOWN - {e}")
            if self.last_status != "DOWN":
                self.alerts.alert_error(
                    message=f"L'API {self.url} est DOWN : {e}",
                    source=self.source
                )
            self.last_status = "DOWN"

    def run(self):
        loger.info(f"Démarrage du monitoring API {self.url}")
        self.alerts.alert_info(
            message=f"Monitoring API démarré - {self.url}",
            source=self.source
        )

        try:
            while self.running:
                self.check_api()
                time.sleep(self.check_interval)
        except KeyboardInterrupt:
            loger.info("Arrêt du monitoring API demandé")
        self.alerts.alert_info(
            message=f"Monitoring API {self.url} arrêté",
            source=self.source
        )

