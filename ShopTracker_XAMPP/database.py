from flask_mysqldb import MySQL

mysql = MySQL()

def init_app(app):
    from config import MYSQL_HOST, MYSQL_USER, MYSQL_PASSWORD, MYSQL_DB
    app.config['MYSQL_HOST']     = MYSQL_HOST
    app.config['MYSQL_USER']     = MYSQL_USER
    app.config['MYSQL_PASSWORD'] = MYSQL_PASSWORD
    app.config['MYSQL_DB']       = MYSQL_DB
    mysql.init_app(app)

def init_db():
    cur = mysql.connection.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id         INT AUTO_INCREMENT PRIMARY KEY,
            username   VARCHAR(80)  NOT NULL,
            email      VARCHAR(150) UNIQUE NOT NULL,
            password   VARCHAR(255) NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS searches (
            id          INT AUTO_INCREMENT PRIMARY KEY,
            user_id     INT,
            url         TEXT,
            prix_min    DECIMAL(10,3),
            prix_max    DECIMAL(10,3),
            nb_results  INT DEFAULT 0,
            searched_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    """)
    mysql.connection.commit()
    cur.close()

def create_user(username, email, password_hash):
    try:
        cur = mysql.connection.cursor()
        cur.execute(
            "INSERT INTO users (username, email, password) VALUES (%s, %s, %s)",
            (username, email, password_hash)
        )
        mysql.connection.commit()
        uid = cur.lastrowid
        cur.close()
        return uid
    except Exception:
        return None

def get_user_by_email(email):
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM users WHERE email = %s", (email,))
    row = cur.fetchone()
    cur.close()
    if row:
        return {'id': row[0], 'username': row[1], 'email': row[2], 'password': row[3]}
    return None

def save_search(user_id, url, prix_min, prix_max, nb_results):
    cur = mysql.connection.cursor()
    cur.execute(
        "INSERT INTO searches (user_id, url, prix_min, prix_max, nb_results) VALUES (%s,%s,%s,%s,%s)",
        (user_id, url, prix_min, prix_max, nb_results)
    )
    mysql.connection.commit()
    cur.close()

def get_user_searches(user_id, limit=8):
    cur = mysql.connection.cursor()
    cur.execute(
        "SELECT url, prix_min, prix_max, nb_results, searched_at FROM searches WHERE user_id=%s ORDER BY searched_at DESC LIMIT %s",
        (user_id, limit)
    )
    rows = cur.fetchall()
    cur.close()
    return [{'url': r[0], 'prix_min': r[1], 'prix_max': r[2], 'nb_results': r[3], 'searched_at': r[4]} for r in rows]
