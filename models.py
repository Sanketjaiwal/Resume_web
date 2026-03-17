from database import get_db

def create_user(name, email, password):
    db = get_db()
    try:
        db.execute(
            "INSERT INTO users (name, email, password) VALUES (?, ?, ?)",
            (name, email, password),
        )
        db.commit()
        return True
    except db.IntegrityError:
        return False

def get_user_by_email(email):
    db = get_db()
    user = db.execute(
        "SELECT * FROM users WHERE email = ?", (email,)
    ).fetchone()
    return user

def save_resume(user_id, template_id, content):
    db = get_db()
    try:
        db.execute(
            "INSERT INTO resumes (user_id, template_id, content) VALUES (?, ?, ?)",
            (user_id, template_id, content),
        )
        db.commit()
        return True
    except Exception as e:
        print(f"Error saving resume: {e}")
        return False

def get_user_resumes(user_id):
    db = get_db()
    resumes = db.execute(
        "SELECT * FROM resumes WHERE user_id = ?", (user_id,)
    ).fetchall()
    return resumes