import os
import time
import hashlib
from logger import loger
from alerter import AlertManager


CRITICAL_EXTENSIONS = {".exe", ".dll", ".bat", ".ps1", ".vbs"}
IGNORED_EXTENSIONS = {".class", ".java", ".pdf", ".txt"}
ALERT_COOLDOWN = 300  # 5 minutes


class FileMonitor:
    def __init__(self, path, alert_manager: AlertManager, check_interval=10):
        self.path = path
        self.alerts = alert_manager
        self.check_interval = check_interval
        self.running = True
        self.source = "FileMonitor"

        self.is_dir = os.path.isdir(path)
        self.is_file = os.path.isfile(path)

        self.state = {}        # état précédent
        self.last_alert = {}   # cooldown par fichier

    # SCORES ET DÉCISION
    def compute_risk_score(self, path, old, new):
        score = 0

        # Extension critique
        if new["ext"].lower() in {".exe", ".dll", ".bat", ".ps1", ".vbs"}:
            score += 30

        # Changement de hash
        if old and old.get("hash") != new.get("hash"):
            score += 30

        # Variation de taille >100 KB
        if old and abs(new.get("size", 0) - old.get("size", 0)) > 1024 * 100:
            score += 15

        # Chemin sensible
        if any(x in path for x in ["Program Files", "System32", "Windows"]):
            score += 15

        # Fréquence élevée (cooldown)
        if not self.can_alert(path):
            score += 10

        return score
    
    # Utilitaires
    # contrôle du cooldown
    def can_alert(self, path):
        now = time.time()
        last = self.last_alert.get(path, 0)
        if now - last > ALERT_COOLDOWN:
            self.last_alert[path] = now
            return True
        return False
    #hash fichier
    def compute_hash(self, file_path):
        try:
            h = hashlib.sha256()
            with open(file_path, "rb") as f:
                for chunk in iter(lambda: f.read(4096), b""):
                    h.update(chunk)
            return h.hexdigest()
        except Exception:
            return None
    #info fichier
    def get_file_info(self, file_path):
        stat = os.stat(file_path)
        return {
            "hash": self.compute_hash(file_path),
            "size": stat.st_size,
            "ext": os.path.splitext(file_path)[1].lower()
        }


    # SCAN INITIAL
    def initial_directory_scan(self):
        loger.info(f"Scan initial du dossier : {self.path}")

        self.alerts.alert_user(
            message=(
                f"Un scan silencieux du dossier suivant a commencé :\n\n"
                f"{self.path}\n\n"
                f"Cette opération peut prendre du temps."
            ),
            source=self.source
        )

        for root, _, files in os.walk(self.path):
            for file in files:
                full_path = os.path.join(root, file)
                self.state[full_path] = self.get_file_info(full_path)

        self.alerts.alert_user(
            message=(
                f"Le scan silencieux du dossier est terminé :\n\n"
                f"{self.path}\n\n"
                f"La surveillance en temps réel est maintenant active."
            ),
            source=self.source
        )

        loger.info("Scan initial terminé")

    # SURVEILLANCE DOSSIER
    def check_directory(self):
        current_state = {}

        # SCAN ACTUEL
        for root, dirs, files in os.walk(self.path):
            # Ajouter les dossiers
            for d in dirs:
                full_dir_path = os.path.join(root, d)
                current_state[full_dir_path] = {"is_dir": True}

            # Ajouter les fichiers
            for file in files:
                full_path = os.path.join(root, file)
                info = self.get_file_info(full_path)
                ext = info["ext"]
                current_state[full_path] = info

                # Extensions ignorées
                if ext in IGNORED_EXTENSIONS:
                    continue

                # Nouveau fichier
                if full_path not in self.state:
                    if not self.can_alert(full_path):
                        continue
                    if ext in CRITICAL_EXTENSIONS:
                        self.alerts.alert_error(
                            message=f"NOUVEAU FICHIER CRITIQUE détecté : {full_path}",
                            source=self.source
                        )
                    else:
                        self.alerts.alert_warning(
                            message=f"Nouveau fichier détecté : {full_path}",
                            source=self.source
                        )
                    continue

                # Modification
                old = self.state[full_path]
                if old.get("hash") != info.get("hash"):
                    if not self.can_alert(full_path):
                        continue
                    if ext in CRITICAL_EXTENSIONS:
                        self.alerts.alert_warning(
                            message=f"Fichier critique modifié : {full_path}",
                            source=self.source
                        )
                    else:
                        self.alerts.alert_info(
                            message=f"Fichier modifié : {full_path}",
                            source=self.source
                        )

        # Vérifier suppression
        for old_path in self.state:
            if old_path not in current_state:
                if self.can_alert(old_path):
                    if self.state[old_path].get("is_dir"):
                        self.alerts.alert_error(
                            message=f"Dossier supprimé : {old_path}",
                            source=self.source
                        )
                    else:
                        self.alerts.alert_error(
                            message=f"Fichier supprimé : {old_path}",
                            source=self.source
                        )

        # Mettre à jour l'état
        self.state = current_state


    
    # SURVEILLANCE FICHIER SINGULIER
    def check_file(self):
        exists = os.path.exists(self.path)
        old = self.state.get(self.path)

        # Fichier supprimé
        if not exists:
            if old:  # Si avant il existait
                loger.warning(f"Fichier supprimé : {self.path}")
                self.alerts.alert_error(
                    message=f"Fichier supprimé : {self.path}",
                    source=self.source
                )
                self.state[self.path] = None  # On marque comme supprimé
            return

        # Fichier restauré
        if old is None:
            loger.info(f"Fichier restauré : {self.path}")
            self.alerts.alert_info(
                message=f"Fichier restauré : {self.path}",
                source=self.source
            )

        # Vérification des modifications
        info = self.get_file_info(self.path)
        score = self.compute_risk_score(self.path, old, info)

        # Détection selon risque / extension
        if info["ext"].lower() in {".exe", ".dll", ".bat", ".ps1", ".vbs"}:
            self.alerts.alert_error(
                message=f"Fichier critique détecté ({score}/100) : {self.path}",
                source=self.source
            )
        elif old and old.get("hash") != info.get("hash"):
            self.alerts.alert_warning(
                message=f"Fichier modifié ({score}/100) : {self.path}",
                source=self.source
            )

        # Mise à jour de l'état
        self.state[self.path] = info

    # BOUCLE PRINCIPALE
    
    def run(self):
        loger.info(f"Démarrage monitoring : {self.path}")

        if self.is_dir:
            self.initial_directory_scan()

        try:
            while self.running:
                if self.is_dir:
                    self.check_directory()
                elif self.is_file:
                    self.check_file()   #  C’est là qu’on surveille le fichier
                else:
                    loger.error("Chemin invalide")

                time.sleep(self.check_interval)

        except KeyboardInterrupt:
            loger.info("Arrêt demandé")

        self.alerts.alert_info(
            message=f"Monitoring arrêté : {self.path}",
            source=self.source
        )

