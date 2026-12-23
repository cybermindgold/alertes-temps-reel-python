# Système d'alertes en temps réel

Application Windows en Python qui surveille un ordinateur et des services web, puis prévient par
e-mail dès qu'un problème apparaît.

Projet individuel d'Abdoul Djalilou Compaoré, module Programmation orientée objet, ENSA Tétouan,
2025-2026.

## Ce qui est surveillé

| Module | Rôle |
|---|---|
| `monitor_website.py` | un site web répond-il ? |
| `monitor_api.py` | une API répond-elle, avec le champ attendu ? |
| `monitor_files.py` | fichiers ajoutés, modifiés (empreinte SHA-256) ou supprimés |
| `monitor_services.py` | un service Windows est-il arrêté ? |
| `monitor_system.py` | processeur, mémoire et disque au-dessus d'un seuil |

Chaque module tourne dans son propre thread. Toutes les alertes passent par `AlertManager`, qui les
envoie par e-mail, les écrit dans un journal et les enregistre dans une base SQLite.

## Installation

```powershell
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt
```

## Lancement

Le compte d'envoi est lu dans deux variables d'environnement. Avec Gmail, utiliser un mot de passe
d'application, jamais le mot de passe du compte.

```powershell
$env:ALERTE_EMAIL = "adresse_d_envoi"
$env:ALERTE_MOT_DE_PASSE = "mot_de_passe_d_application"
.venv\Scripts\python src\interface.py
```

Dans la fenêtre, saisir l'adresse qui recevra les alertes, choisir les surveillances, puis démarrer.

## Limites

- La surveillance des services fonctionne seulement sous Windows.
- Les fichiers sont relus à chaque passage : à éviter sur un très grand dossier.
- Un site ou une API qui répond avec un code d'erreur déclenche une alerte à chaque vérification,
  sans délai entre deux e-mails.
