============================================================
  SHOPTRACKER — Guide installation XAMPP
  Version MySQL (plus simple que PostgreSQL)
============================================================

STRUCTURE :
  ShopTracker/
  ├── app.py
  ├── config.py
  ├── database.py
  ├── scraper.py
  ├── requirements.txt
  └── templates/
      ├── login.html
      ├── search.html
      └── results.html

============================================================
  ETAPE 1 — Installer XAMPP
============================================================
1. Telecharge XAMPP sur https://www.apachefriends.org
2. Installe-le (tout par defaut)
3. Ouvre XAMPP Control Panel
4. Clique START sur "MySQL" (Apache pas necessaire)

============================================================
  ETAPE 2 — Creer la base de donnees
============================================================
1. Dans XAMPP Control Panel, clique "Admin" sur MySQL
   → Ca ouvre phpMyAdmin dans ton navigateur
2. En haut a gauche, clique "Nouveau"
3. Nom de la base : shoptracker → Cree
   (Les tables seront creees automatiquement au 1er lancement)

============================================================
  ETAPE 3 — Installer les dependances Python
============================================================
Ouvre CMD dans le dossier ShopTracker :

  py -3.10 -m pip install flask flask-mysqldb werkzeug requests beautifulsoup4

IMPORTANT : flask-mysqldb necessite aussi :
  py -3.10 -m pip install mysqlclient

Si erreur avec mysqlclient, telecharge le wheel ici :
  https://www.lfd.uci.edu/~gohlke/pythonlibs/#mysqlclient
  Puis : py -3.10 -m pip install mysqlclient‑2.x.x‑cp310‑win_amd64.whl

============================================================
  ETAPE 4 — Lancer le serveur
============================================================
  py -3.10 app.py

Ouvre : http://127.0.0.1:5000

============================================================
  UTILISATION
============================================================
1. Clique "Inscription" pour creer ton compte
2. Connecte-toi avec email + mot de passe
3. Recherche des produits tunisianet.com.tn
4. Filtre par fourchette de prix en DT

============================================================
  CONFIG (config.py) — XAMPP par defaut
============================================================
MYSQL_HOST     = 'localhost'
MYSQL_USER     = 'root'
MYSQL_PASSWORD = ''        ← vide par defaut dans XAMPP
MYSQL_DB       = 'shoptracker'
============================================================
