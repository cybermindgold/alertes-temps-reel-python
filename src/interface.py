from database import Database
from PyQt6.QtWidgets import (
    QApplication, QWidget, QLabel, QLineEdit, QPushButton, QCheckBox, QTextEdit,
    QVBoxLayout, QHBoxLayout, QGroupBox, QScrollArea, QMessageBox, QStackedLayout,
    QGraphicsDropShadowEffect
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QColor
import os, sys, threading
from alerter import Alerter, AlertManager
from monitor_website import WebsiteMonitor
from monitor_api import APIMonitor
from monitor_files import FileMonitor
from monitor_services import ServiceMonitor
from monitor_system import SystemMonitor


# --- ToggleSwitch déjà défini précédemment
class ToggleSwitch(QWidget):
    def __init__(self, label="", initial=True):
        super().__init__()
        self.layout = QHBoxLayout()
        self.label = QLabel(label)
        self.switch = QPushButton(" ACTIVE " if initial else " DESACTIVE ")
        self.switch.setCheckable(True)
        self.switch.setChecked(initial)
        self.switch.setStyleSheet(self.style_on() if initial else self.style_off())
        self.switch.clicked.connect(self.toggle)
        self.layout.addWidget(self.label)
        self.layout.addWidget(self.switch, alignment=Qt.AlignmentFlag.AlignRight)
        self.setLayout(self.layout)

    def toggle(self):
        if self.switch.isChecked():
            self.switch.setText(" ACTIVE ")
            self.switch.setStyleSheet(self.style_on())
        else:
            self.switch.setText(" DESACTIVE ")
            self.switch.setStyleSheet(self.style_off())

    def is_active(self):
        return self.switch.isChecked()

    def style_on(self):
        return """
            QPushButton {
                background-color: #4CAF50;
                color: white;
                border-radius: 12px;
                font-weight: bold;
                min-width: 50px;
            }
        """

    def style_off(self):
        return """
            QPushButton {
                background-color: #f44336;
                color: white;
                border-radius: 12px;
                font-weight: bold;
                min-width: 50px;
            }
        """

# Main de l'Application avec page d'accueil
class MonitorApp(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("🛡️ Système d'Alerte Temps Réel")
        self.setGeometry(250, 100, 700, 600)
        self.setStyleSheet("background-color: #f9f9f9;")
        
        self.monitors = []
        self.monitor_threads = []

        # --- Layout empilé pour page d'accueil et interface principale
        self.stacked_layout = QStackedLayout()
        self.setLayout(self.stacked_layout)

        self.init_welcome()
        self.init_ui()  # interface principale

        # Afficher d'abord la page d'accueil
        self.stacked_layout.setCurrentWidget(self.welcome_widget)

    # --- Page d'accueil
    from PyQt6.QtWidgets import QLabel, QPushButton, QWidget, QVBoxLayout, QGraphicsDropShadowEffect
    from PyQt6.QtCore import Qt
    from PyQt6.QtGui import QFont, QColor

    def init_welcome(self):
        self.welcome_widget = QWidget()

        # Layout principal pour centrer verticalement et horizontalement
        main_layout = QVBoxLayout(self.welcome_widget)
        main_layout.setContentsMargins(50, 0, 50, 0)
        main_layout.setSpacing(20)
        main_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Fond coloré avec gradient
        self.welcome_widget.setStyleSheet("""
            QWidget {
                background: qlineargradient(
                    x1:0, y1:0, x2:1, y2:1,
                    stop:0 #ffd8b1, stop:1 #fff1c1
                );
            }
        """)

        # Titre
        title = QLabel("🎉 BIENVENU SUR LE PROJET🎉\n DE\nABDOUL DJALILOU COMPAORE\n\nTITRE : Systèmes d'Alerte en Temps Réel en PYTHON")
        title.setFont(QFont("Montserrat", 30, QFont.Weight.Bold))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Ombre portée
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(12)
        shadow.setOffset(3, 3)
        shadow.setColor(QColor(0, 0, 0, 160))
        title.setGraphicsEffect(shadow)

        main_layout.addWidget(title)

        # Description
        description = QLabel(
            "🖥️ Surveillez vos sites web\n"
            "📡 Surveillez vos API\n"
            "📁 Surveillez vos dossiers ou fichiers\n"
            "⚙️ Surveillez vos services Windows\n"
            "💻 Surveillez le système (CPU, RAM, Disque)\n\n"
            "Recevez des alertes en temps réel par email !"
        )
        description.setFont(QFont("Montserrat", 13))
        description.setAlignment(Qt.AlignmentFlag.AlignCenter)
        description.setStyleSheet("color: black;")
        main_layout.addWidget(description)

        # Bouton Commencer
        start_btn = QPushButton(" Commencer")
        start_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        start_btn.setFixedWidth(220)
        start_btn.setStyleSheet("""
            QPushButton {
                background-color: #FF5722; 
                color: white; 
                font-weight: bold; 
                padding: 12px;
                border-radius: 10px;
                font-size: 16px;
            }
            QPushButton:hover {
                background-color: #E64A19;
            }
        """)
        start_btn.clicked.connect(self.show_main_interface)
        main_layout.addWidget(start_btn, alignment=Qt.AlignmentFlag.AlignCenter)

        self.stacked_layout.addWidget(self.welcome_widget)


    #  Afficher l'interface principale
    def show_main_interface(self):
        self.stacked_layout.setCurrentWidget(self.main_widget)

    #  Interface principale 
    def init_ui(self):
        self.main_widget = QWidget()
        main_layout = QVBoxLayout()
        main_layout.setSpacing(15)

        # Email Section
        email_group = QGroupBox("📧 Email pour notifications (Ce Champ est obligatoire!!!!)")
        email_group.setStyleSheet("QGroupBox {font-weight: bold;}")
        email_layout = QHBoxLayout()
        self.email_entry = QLineEdit()
        self.email_entry.setPlaceholderText("exemple@domaine.com")
        email_layout.addWidget(QLabel("Email:"))
        email_layout.addWidget(self.email_entry)
        email_group.setLayout(email_layout)
        main_layout.addWidget(email_group)

        # Monitoring et Options avec toggles coulissants
        monitor_group = QGroupBox("🖥️ Types de monitoring (Passez de ON a OFF si vous ne voulez pas surveiller un type de monitoring)")
        monitor_group.setStyleSheet("QGroupBox {font-weight: bold;}")
        monitor_layout = QVBoxLayout()
        self.website_toggle = ToggleSwitch("Site Web", True)
        self.api_toggle = ToggleSwitch("API", True)
        self.file_toggle = ToggleSwitch("Fichier/Dossier", True)
        self.service_toggle = ToggleSwitch("Services", True)
        self.system_toggle = ToggleSwitch("Système", True)
        for t in [self.website_toggle, self.api_toggle, self.file_toggle, self.service_toggle, self.system_toggle]:
            monitor_layout.addWidget(t)
        monitor_group.setLayout(monitor_layout)
        main_layout.addWidget(monitor_group)

        #Parametres
        param_group = QGroupBox("⚙️ Paramètres de monitoring( Assurerez-vous que les champs correspondent aux types de monitoring activés )")
        param_group.setStyleSheet("QGroupBox {font-weight: bold;}")
        param_layout = QVBoxLayout()
        self.url_website = QLineEdit()
        self.url_website.setPlaceholderText("https://google.com")
        param_layout.addWidget(QLabel("URL du site web :"))
        param_layout.addWidget(self.url_website)
        self.url_api = QLineEdit("https://jsonplaceholder.typicode.com/todos/1")
        self.api_field = QLineEdit("title")
        param_layout.addWidget(QLabel("URL de l'API :"))
        param_layout.addWidget(self.url_api)
        param_layout.addWidget(QLabel("Champ attendu dans l'API :"))
        param_layout.addWidget(self.api_field)
        self.file_path = QLineEdit()
        self.file_path.setPlaceholderText("C:/chemin/vers/fichier.txt ou C:/chemin/vers/dossier")
        param_layout.addWidget(QLabel("Chemin du fichier ou du dossier à surveiller :"))
        param_layout.addWidget(self.file_path)
        self.services_entry = QLineEdit()
        self.services_entry.setPlaceholderText("MYSQL80,wuauserv")
        param_layout.addWidget(QLabel("Services Windows à surveiller (séparés par des virgules) :"))
        param_layout.addWidget(self.services_entry)
        param_group.setLayout(param_layout)
        main_layout.addWidget(param_group)

        # Buttons
        btn_layout = QHBoxLayout()
        self.start_btn = QPushButton(" Démarrer")
        self.start_btn.setStyleSheet("""
            QPushButton {background-color: #4CAF50; color: white; font-weight: bold; padding: 8px; border-radius: 5px;}
            QPushButton:hover {background-color: #45a049;}
        """)
        self.start_btn.clicked.connect(self.start_monitoring)
        self.stop_btn = QPushButton(" Arrêter")
        self.stop_btn.setStyleSheet("""
            QPushButton {background-color: #f44336; color: white; font-weight: bold; padding: 8px; border-radius: 5px;}
            QPushButton:hover {background-color: #da190b;}
        """)
        self.stop_btn.clicked.connect(self.stop_monitoring)
        btn_layout.addWidget(self.start_btn)
        btn_layout.addWidget(self.stop_btn)
        main_layout.addLayout(btn_layout)

        # Log Section
        log_group = QGroupBox("📜 Journal du monitoring")
        log_group.setStyleSheet("QGroupBox {font-weight: bold;}")
        log_layout = QVBoxLayout()
        self.log_output = QTextEdit()
        self.log_output.setReadOnly(True)
        self.log_output.setFont(QFont("Courier", 10))
        log_layout.addWidget(self.log_output)
        log_group.setLayout(log_layout)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setWidget(log_group)
        main_layout.addWidget(scroll)

        self.main_widget.setLayout(main_layout)
        self.stacked_layout.addWidget(self.main_widget)

    # Logging
    def log(self, message):
        self.log_output.append(message)
        self.log_output.verticalScrollBar().setValue(self.log_output.verticalScrollBar().maximum())

    # Start Monitoring
    def start_monitoring(self):
        user_email = self.email_entry.text()
        db = Database()
                
        if not user_email:
            QMessageBox.critical(self, "Erreur", "Veuillez entrer un email valide")
            return

        # Compte d'envoi lu dans l'environnement : jamais de mot de passe dans le code
        sender_email = os.environ.get("ALERTE_EMAIL")
        sender_password = os.environ.get("ALERTE_MOT_DE_PASSE")
        if not sender_email or not sender_password:
            QMessageBox.critical(self, "Erreur",
                                 "Définissez ALERTE_EMAIL et ALERTE_MOT_DE_PASSE (voir le README)")
            return

        alerter_obj = Alerter(sender_email=sender_email,
                              sender_password=sender_password)
        alerter_obj.database = db
        alerter = AlertManager(alerter_obj, default_email=user_email)

        self.monitors = []
        self.monitor_threads = []

        # Website
        if self.website_toggle.is_active():
            website_monitor = WebsiteMonitor(
                url=self.url_website.text(),
                alert_manager=alerter,
                timeout=5,
                check_interval=10
            )
            self.monitors.append(website_monitor)
            t = threading.Thread(target=website_monitor.run, daemon=True)
            t.start()
            self.monitor_threads.append(t)
            self.log(f"Monitoring site web démarré : {self.url_website.text()}")

        # API
        if self.api_toggle.is_active():
            api_monitor = APIMonitor(
                url=self.url_api.text(),
                alert_manager=alerter,
                expected_field=self.api_field.text(),
                timeout=5,
                check_interval=10
            )
            self.monitors.append(api_monitor)
            t = threading.Thread(target=api_monitor.run, daemon=True)
            t.start()
            self.monitor_threads.append(t)
            self.log(f"Monitoring API démarré : {self.url_api.text()}")

        # Dossier/Fichier
        if self.file_toggle.is_active():
            file_monitor = FileMonitor(
                path=self.file_path.text(),
                alert_manager=alerter,
                check_interval=5
            )
            self.monitors.append(file_monitor)
            t = threading.Thread(target=file_monitor.run, daemon=True)
            t.start()
            self.monitor_threads.append(t)
            self.log(f"Monitoring fichier démarré : {self.file_path.text()}")

        # Services
        if self.service_toggle.is_active():
            services = [s.strip() for s in self.services_entry.text().split(",")]
            service_monitor = ServiceMonitor(
                services=services,
                alert_manager=alerter,
                check_interval=15
            )
            self.monitors.append(service_monitor)
            t = threading.Thread(target=service_monitor.run, daemon=True)
            t.start()
            self.monitor_threads.append(t)
            self.log(f"Monitoring services démarré : {', '.join(services)}")

        # Systemes
        if self.system_toggle.is_active():
            system_monitor = SystemMonitor(
                alert_manager=alerter,
                cpu_warn=70, cpu_crit=90,
                ram_warn=75, ram_crit=90,
                disk_warn=80, disk_crit=95,
                check_interval=10
            )
            self.monitors.append(system_monitor)
            t = threading.Thread(target=system_monitor.run, daemon=True)
            t.start()
            self.monitor_threads.append(t)
            self.log("Monitoring système démarré")

        QMessageBox.information(self, "Info", "Monitoring démarré !")

    # Stop Monitoring
    def stop_monitoring(self):
        for monitor in self.monitors:
            monitor.running = False
        for t in self.monitor_threads:
            t.join(timeout=1)
        self.log("Tous les monitors ont été arrêtés !")
        QMessageBox.information(self, "Info", "Monitoring arrêté !")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MonitorApp()
    window.show()
    sys.exit(app.exec())

