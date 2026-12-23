import time
import subprocess
from logger import loger
from alerter import AlertManager

class ServiceMonitor:

    # Initialisation
    def __init__(self, services, alert_manager: AlertManager, check_interval=30):
        self.services = services
        self.alerts = alert_manager
        self.check_interval = check_interval
        self.last_status = {}
        self.running = True
        self.source = "ServiceMonitor"

    # Obtention du statut d'un service
    def get_service_status(self, service_name):
        try:
            result = subprocess.check_output(
                ["sc", "query", service_name],
                stderr=subprocess.STDOUT,
                text=True
            )
            for line in result.splitlines():
                if "STATE" in line:
                    if "RUNNING" in line:
                        return "RUNNING"
                    elif "STOPPED" in line:
                        return "STOPPED"
            return "UNKNOWN"
        except subprocess.CalledProcessError:
            return "NOT_FOUND"

    # Vérification des services
    def check_services(self):
        for service in self.services:
            status = self.get_service_status(service)
            last = self.last_status.get(service)
            loger.info(f"Service {service} : {status}")
            if last is None:
                self.last_status[service] = status
                continue

            if status != last:
                if status == "STOPPED":
                    self.alerts.alert_error(
                        message=f"Le service {service} est ARRÊTÉ",
                        source=self.source
                    )
                elif status == "RUNNING":
                    self.alerts.alert_info(
                        message=f"Le service {service} est de nouveau ACTIF",
                        source=self.source
                    )
                self.last_status[service] = status

    # BOUCLE PRINCIPALE
    
    def run(self):
        loger.info("Démarrage du monitoring des services")
        self.alerts.alert_info(
            message="Monitoring des services démarré",
            source=self.source
        )
        try:
            while self.running:
                self.check_services()
                time.sleep(self.check_interval)
        except KeyboardInterrupt:
            loger.info("Arrêt du monitoring services demandé")
        self.alerts.alert_info(
            message="Monitoring des services arrêté",
            source=self.source
        )
