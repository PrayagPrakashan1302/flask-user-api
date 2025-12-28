from flask import Flask,request,jsonify
from database import create_table,get_connection


app = Flask(__name__)

#Create table when app starts

create_table()

@app.route("/users", methods=["POST"])
def add_user():
    data=request.get_json()

    name=data.get("name")
    email=data.get("email")

    if not name or not email:
        return jsonify({"error":"Name and email are requires"}),400
    
    conn=get_connection()
    cursor=conn.cursor()


    try:
        cursor.execute("INSERT INTO users (name,email) VALUES (?,?)",(name,email))
        conn.commit()
    except Exception as e:
        return jsonify({"error":str(e)}),400
    finally:
        conn.close()

    return jsonify({"Message":"User created successfully"}),201


@app.route("/users",methods=["GET"])
def get_users():
    conn=get_connection()
    cursor=conn.cursor()

    cursor.execute("SELECT id ,name , email FROM users")
    users=cursor.fetchall()
    conn.close()


    result=[]
    for user in users:
        result.append({
            "id":user[0],
            "name":user[1],
            "email":user[2]
        })

    return jsonify((result)),200


@app.route("/users/<int:user_id>",methods=["DELETE"])
def delete_user(user_id):
    conn=get_connection()
    cursor=conn.cursor()

    cursor.execute("DELETE FROM users WHERE id = ?",(user_id,))
    conn.commit()
    conn.close()

    return jsonify({"message":"User deleted"}),200


if __name__=="__main__":
    app.run(debug=True)