from flask import Flask,request,jsonify,render_template,redirect,url_for
from database import create_table,get_connection
import sqlite3


app = Flask(__name__)

#Create table when app starts

create_table()

#---------------------API ROUTES-----------------------
@app.route("/users", methods=["POST"])
def add_user():
    data = request.get_json()

    if not data:
        return jsonify({"error": "JSON body required"}), 400

    name = data.get("name")
    email = data.get("email")

    if not name or not email:
        return jsonify({"error": "Name and email are required"}), 400

    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(
            "INSERT INTO users (name, email) VALUES (?, ?)",
            (name, email)
        )
        conn.commit()
    except sqlite3.IntegrityError:
        return jsonify({"error": "Email already exists"}), 400
    finally:
        conn.close()

    return jsonify({"message": "User created successfully"}), 201


@app.route("/users", methods=["GET"])
def get_users():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT id, name, email FROM users")
    rows = cursor.fetchall()
    conn.close()

    users = [
        {"id": r[0], "name": r[1], "email": r[2]}
        for r in rows
    ]

    return jsonify(users), 200


@app.route("/users/<int:user_id>", methods=["DELETE"])
def delete_user(user_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM users WHERE id = ?", (user_id,))
    conn.commit()
    conn.close()

    return jsonify({"message": "User deleted"}), 200


# ---------------- UI ROUTES ---------------- #

@app.route("/", methods=["GET", "POST"])
def users_ui():
    conn = get_connection()
    cursor = conn.cursor()
    error = None

    if request.method == "POST":
        name = request.form.get("name")
        email = request.form.get("email")

        if not name or not email:
            error = "Name and Email are required"
        else:
            try:
                cursor.execute(
                    "INSERT INTO users (name, email) VALUES (?, ?)",
                    (name, email)
                )
                conn.commit()
            except sqlite3.IntegrityError:
                error = "Email already exists"

    cursor.execute("SELECT id, name, email FROM users")
    rows = cursor.fetchall()
    conn.close()

    users = [{"id": r[0], "name": r[1], "email": r[2]} for r in rows]

    return render_template("users.html", users=users, error=error)


@app.route("/delete/<int:user_id>")
def delete_user_ui(user_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM users WHERE id = ?", (user_id,))
    conn.commit()
    conn.close()

    return redirect(url_for("users_ui"))


if __name__=="__main__":
    app.run(debug=True)