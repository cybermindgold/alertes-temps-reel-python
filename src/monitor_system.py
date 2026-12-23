import time
import psutil
from logger import loger
from alerter import AlertManager

# Utilitaire pour obtenir les infos d'un processus par son exécutable

def get_process_info_by_exe(exe_path):
        """
        Retourne les informations d'un processus à partir
        du chemin de l'exécutable (si en cours d'exécution)
        """
        for proc in psutil.process_iter(['pid', 'name', 'exe', 'cpu_percent', 'memory_percent']):
            try:
                if proc.info['exe'] and proc.info['exe'].lower() == exe_path.lower():
                    return {
                        "pid": proc.info['pid'],
                        "name": proc.info['name'],
                        "exe": proc.info['exe'],
                        "cpu": proc.info['cpu_percent'],
                        "memory": proc.info['memory_percent']
                    }
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue

        return None

# Monitor Système

class SystemMonitor:
    def __init__(
        self,
        alert_manager: AlertManager,
        cpu_warn=70, cpu_crit=90,
        ram_warn=75, ram_crit=90,
        disk_warn=80, disk_crit=95,
        check_interval=10
    ):
        self.alerts = alert_manager
        self.cpu_warn = cpu_warn
        self.cpu_crit = cpu_crit
        self.ram_warn = ram_warn
        self.ram_crit = ram_crit
        self.disk_warn = disk_warn
        self.disk_crit = disk_crit
        self.check_interval = check_interval
        self.last_state = {"cpu": "OK", "ram": "OK", "disk": "OK"}
        self.running = True
        self.source = "SystemMonitor"


    # Vérifications individuelles
    def check_cpu(self):
        cpu = psutil.cpu_percent(interval=1)
        loger.info(f"CPU : {cpu}%")
        if cpu >= self.cpu_crit:
            return "CRITICAL", f"CPU critique : {cpu}%"
        elif cpu >= self.cpu_warn:
            return "WARNING", f"CPU élevé : {cpu}%"
        else:
            return "OK", f"CPU normal : {cpu}%"

    # Vérification RAM
    def check_ram(self):
        ram = psutil.virtual_memory().percent
        loger.info(f"RAM : {ram}%")
        if ram >= self.ram_crit:
            return "CRITICAL", f"RAM critique : {ram}%"
        elif ram >= self.ram_warn:
            return "WARNING", f"RAM élevée : {ram}%"
        else:
            return "OK", f"RAM normale : {ram}%"

    # Vérification Disque

    def check_disk(self):
        disk = psutil.disk_usage("/").percent
        loger.info(f"Disque : {disk}%")
        if disk >= self.disk_crit:
            return "CRITICAL", f"Disque critique : {disk}%"
        elif disk >= self.disk_warn:
            return "WARNING", f"Disque élevé : {disk}%"
        else:
            return "OK", f"Disque normal : {disk}%"

    # Gestion des états et alertes

    def handle_state(self, component, state, message):
        last = self.last_state[component]
        if state != last:
            if state == "CRITICAL":
                self.alerts.alert_error(message=message, source=self.source)
            elif state == "WARNING":
                self.alerts.alert_warning(message=message, source=self.source)
            elif state == "OK" and last != "OK":
                self.alerts.alert_info(message=f"{component.upper()} revenu à la normale", source=self.source)
            self.last_state[component] = state

    # BOUCLE PRINCIPALE
    
    def run(self):
        loger.info("Démarrage du monitoring système")
        self.alerts.alert_info(message="Monitoring système démarré", source=self.source)
        try:
            while self.running:
                cpu_state, cpu_msg = self.check_cpu()
                ram_state, ram_msg = self.check_ram()
                disk_state, disk_msg = self.check_disk()
                self.handle_state("cpu", cpu_state, cpu_msg)
                self.handle_state("ram", ram_state, ram_msg)
                self.handle_state("disk", disk_state, disk_msg)
                time.sleep(self.check_interval)
        except KeyboardInterrupt:
            loger.info("Arrêt du monitoring système demandé")
        self.alerts.alert_info(message="Monitoring système arrêté", source=self.source)

