import os, sqlite3
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session, jsonify, flash
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "replace-this-secret-in-production")
DB = os.environ.get("DATABASE_PATH", "taskflow.db")

def connect():
    c=sqlite3.connect(DB); c.row_factory=sqlite3.Row; return c

def init_db():
    with connect() as c:
        c.execute("CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, name TEXT NOT NULL, email TEXT UNIQUE NOT NULL, password TEXT NOT NULL)")
        c.execute("""CREATE TABLE IF NOT EXISTS tasks(id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL, title TEXT NOT NULL, description TEXT DEFAULT '', priority TEXT DEFAULT 'Medium', status TEXT DEFAULT 'Pending', due_date TEXT DEFAULT '', created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP, FOREIGN KEY(user_id) REFERENCES users(id))""")

def user():
    if not session.get("user_id"): return None
    with connect() as c: return c.execute("SELECT id,name,email FROM users WHERE id=?", (session["user_id"],)).fetchone()

def protected(fn):
    @wraps(fn)
    def inner(*a,**kw):
        if not user():
            if request.path.startswith("/api/"): return jsonify(error="Login required"),401
            return redirect(url_for("login"))
        return fn(*a,**kw)
    return inner

@app.route("/")
def home(): return redirect(url_for("dashboard")) if user() else render_template("landing.html")

@app.route("/register", methods=["GET","POST"])
def register():
    if request.method=="POST":
        name=request.form.get("name","").strip(); email=request.form.get("email","").strip().lower(); pw=request.form.get("password","")
        if not name or not email or len(pw)<8:
            flash("Enter your name and email. Password must be at least 8 characters.","error")
        else:
            try:
                with connect() as c:
                    cur=c.execute("INSERT INTO users(name,email,password) VALUES(?,?,?)",(name,email,generate_password_hash(pw)))
                    session.clear(); session["user_id"]=cur.lastrowid
                return redirect(url_for("dashboard"))
            except sqlite3.IntegrityError: flash("This email is already registered.","error")
    return render_template("auth.html",mode="register")

@app.route("/login", methods=["GET","POST"])
def login():
    if request.method=="POST":
        with connect() as c: u=c.execute("SELECT * FROM users WHERE email=?",(request.form.get("email","").strip().lower(),)).fetchone()
        if u and check_password_hash(u["password"],request.form.get("password","")):
            session.clear(); session["user_id"]=u["id"]; return redirect(url_for("dashboard"))
        flash("Email or password is incorrect.","error")
    return render_template("auth.html",mode="login")

@app.post("/logout")
def logout(): session.clear(); return redirect(url_for("home"))

@app.route("/dashboard")
@protected
def dashboard():
    u=user()
    with connect() as c: tasks=c.execute("SELECT * FROM tasks WHERE user_id=? ORDER BY created_at DESC",(u["id"],)).fetchall()
    return render_template("dashboard.html",user=u,tasks=tasks)

@app.route("/api/tasks",methods=["GET","POST"])
@protected
def tasks_api():
    u=user()
    if request.method=="GET":
        with connect() as c: rows=c.execute("SELECT * FROM tasks WHERE user_id=? ORDER BY created_at DESC",(u["id"],)).fetchall()
        return jsonify([dict(x) for x in rows])
    d=request.get_json(silent=True) or request.form; title=str(d.get("title","")).strip(); priority=d.get("priority","Medium")
    if not title: return jsonify(error="Task title is required"),400
    if priority not in ("Low","Medium","High"): return jsonify(error="Invalid priority"),400
    with connect() as c:
        cur=c.execute("INSERT INTO tasks(user_id,title,description,priority,due_date) VALUES(?,?,?,?,?)",(u["id"],title,d.get("description",""),priority,d.get("due_date","")))
        row=c.execute("SELECT * FROM tasks WHERE id=?",(cur.lastrowid,)).fetchone()
    return (jsonify(dict(row)),201) if request.is_json else redirect(url_for("dashboard"))

@app.route("/api/tasks/<int:task_id>",methods=["PATCH","DELETE"])
@protected
def task_api(task_id):
    u=user()
    with connect() as c:
        row=c.execute("SELECT * FROM tasks WHERE id=? AND user_id=?",(task_id,u["id"])).fetchone()
        if not row: return jsonify(error="Task not found"),404
        if request.method=="DELETE":
            c.execute("DELETE FROM tasks WHERE id=? AND user_id=?",(task_id,u["id"])); return jsonify(message="Task deleted")
        d=request.get_json(silent=True) or {}; status=d.get("status",row["status"])
        if status not in ("Pending","In Progress","Completed"): return jsonify(error="Invalid status"),400
        title=str(d.get("title",row["title"])).strip()
        if not title: return jsonify(error="Title cannot be empty"),400
        c.execute("UPDATE tasks SET title=?,description=?,priority=?,status=?,due_date=? WHERE id=? AND user_id=?",(title,d.get("description",row["description"]),d.get("priority",row["priority"]),status,d.get("due_date",row["due_date"]),task_id,u["id"]))
        updated=c.execute("SELECT * FROM tasks WHERE id=?",(task_id,)).fetchone()
    return jsonify(dict(updated))

@app.get("/api/health")
def health(): return jsonify(status="ok",service="TaskFlow API")

init_db()
if __name__=="__main__": app.run(host="0.0.0.0",port=int(os.environ.get("PORT",5000)))
