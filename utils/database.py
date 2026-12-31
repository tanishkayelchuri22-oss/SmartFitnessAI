
import sqlite3
import os
import hashlib
import secrets

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "data", "fitness.db")


# ==========================================
# DATABASE CONNECTION
# ==========================================

def get_db():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    return sqlite3.connect(DB_PATH)


# ==========================================
# INITIALIZE DATABASE
# ==========================================

def init_db():
    db = get_db()
    cur = db.cursor()

    # Users table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    """)

    # Workouts table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS workouts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            date TEXT NOT NULL,
            workout TEXT NOT NULL,
            category TEXT NOT NULL,
            duration REAL NOT NULL,
            weight REAL NOT NULL,
            calories REAL NOT NULL
        )
    """)

    # Fitness profiles table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS fitness_profiles (
    username TEXT PRIMARY KEY,
    fitness_goal TEXT DEFAULT 'General Fitness',
    fitness_level TEXT DEFAULT 'Beginner',
    preferred_duration INTEGER DEFAULT 30,
    body_weight REAL,
    FOREIGN KEY (username) REFERENCES users(username)
)
    """)
        # Add body weight to existing databases if missing
    columns = [
        row[1]
        for row in cur.execute(
            "PRAGMA table_info(fitness_profiles)"
        ).fetchall()
    ]

    if "body_weight" not in columns:
        cur.execute(
            "ALTER TABLE fitness_profiles ADD COLUMN body_weight REAL"
        )

    db.commit()
    db.close()


# ==========================================
# PASSWORD SECURITY
# ==========================================

def hash_password(password):
    salt = secrets.token_bytes(16)

    hashed = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        salt,
        100000
    )

    return salt.hex() + ":" + hashed.hex()


def check_password(password, stored):
    salt, saved_hash = stored.split(":")

    hashed = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        bytes.fromhex(salt),
        100000
    )

    return secrets.compare_digest(
        hashed.hex(),
        saved_hash
    )


# ==========================================
# USER REGISTRATION
# ==========================================

def create_user(name, username, password):
    try:
        db = get_db()

        db.execute(
            """
            INSERT INTO users (name, username, password)
            VALUES (?, ?, ?)
            """,
            (name, username, hash_password(password))
        )

        db.commit()
        db.close()

        return True

    except sqlite3.IntegrityError:
        return False


# ==========================================
# USER LOGIN
# ==========================================

def login_user(username, password):
    db = get_db()

    row = db.execute(
        """
        SELECT name, password
        FROM users
        WHERE username = ?
        """,
        (username,)
    ).fetchone()

    db.close()

    if row and check_password(password, row[1]):
        return row[0]

    return None


# ==========================================
# SAVE WORKOUT
# ==========================================

def save_workout(
    username,
    workout,
    category,
    duration,
    weight,
    calories,
    date
):
    db = get_db()

    db.execute(
        """
        INSERT INTO workouts
        (username, date, workout, category, duration, weight, calories)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            username,
            date,
            workout,
            category,
            duration,
            weight,
            calories
        )
    )

    db.commit()
    db.close()


# ==========================================
# GET WORKOUT HISTORY
# ==========================================

def get_workouts(username):
    db = get_db()

    rows = db.execute(
        """
        SELECT date, workout, category, duration, weight, calories
        FROM workouts
        WHERE username = ?
        ORDER BY id DESC
        """,
        (username,)
    ).fetchall()

    db.close()

    return rows


# ==========================================
# SAVE FITNESS PROFILE
# ==========================================

def save_fitness_profile(
    username,
    fitness_goal,
    fitness_level,
    preferred_duration,
    body_weight
):
    db = get_db()

    db.execute(
        """
        INSERT INTO fitness_profiles
        (username, fitness_goal, fitness_level, preferred_duration, body_weight)
        VALUES (?, ?, ?, ?, ?)

        ON CONFLICT(username) DO UPDATE SET
            fitness_goal = excluded.fitness_goal,
            fitness_level = excluded.fitness_level,
            preferred_duration = excluded.preferred_duration,
            body_weight = excluded.body_weight
        """,
        (
            username,
            fitness_goal,
            fitness_level,
            preferred_duration,
            body_weight
        )
    )

    db.commit()
    db.close()


# ==========================================
# GET FITNESS PROFILE
# ==========================================

def get_fitness_profile(username):
    db = get_db()

    row = db.execute(
        """
        SELECT fitness_goal, fitness_level, preferred_duration, body_weight
        FROM fitness_profiles
        WHERE username = ?
        """,
        (username,)
    ).fetchone()

    db.close()

    if row:
        return {
            "fitness_goal": row[0],
            "fitness_level": row[1],
            "preferred_duration": row[2],
            "body_weight": row[3]
        }

    return {
        "fitness_goal": "General Fitness",
        "fitness_level": "Beginner",
        "preferred_duration": 30,
        "body_weight": None
    }
