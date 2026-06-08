from flask import Flask, request, jsonify
import mysql.connector

app = Flask(__name__)

DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'ResetPassword123!', 
    'database': 'PhoneDirectoryDB'
}


# ----------------------------------------------------
# ENDPOINT 1: Mobile Login (SECURITY FIX)
# ----------------------------------------------------
@app.route('/api/login', methods=['POST'])
def mobile_login():
    data = request.json
    username = data.get('username')
    password = data.get('password') # <-- FIX: Grab the password from the phone
    
    conn = mysql.connector.connect(**DB_CONFIG)
    cursor = conn.cursor(dictionary=True)
    
    # <-- FIX: Added password_hash to the SQL query
    query = "SELECT user_id, full_name FROM AppUsers WHERE username = %s AND password_hash = %s AND account_status = 'Active'"
    cursor.execute(query, (username, password))
    user = cursor.fetchone()
    
    conn.close()
    
    if user:
        return jsonify({"status": "success", "message": f"Welcome, {user['full_name']}!", "user_id": user['user_id']}), 200
    else:
        # <-- FIX: This will now trigger for wrong passwords
        return jsonify({"status": "error", "message": "Invalid username or password."}), 401

# ----------------------------------------------------
# ENDPOINT 2: Fetch Contacts
# ----------------------------------------------------
@app.route('/api/contacts/<int:user_id>', methods=['GET'])
def get_contacts(user_id):
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor(dictionary=True)
        query = "SELECT contact_id, first_name, last_name, phone_number, city FROM Contacts WHERE user_id = %s"
        cursor.execute(query, (user_id,))
        contacts = cursor.fetchall()
        cursor.close()
        conn.close()
        return jsonify({"status": "success", "total_contacts": len(contacts), "contacts": contacts}), 200
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

# ----------------------------------------------------
# ENDPOINT 3: Add New Contact (NEW!)
# ----------------------------------------------------
@app.route('/api/add_contact', methods=['POST'])
def add_contact():
    data = request.json
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()
        
        query = "INSERT INTO Contacts (user_id, first_name, last_name, phone_number, city) VALUES (%s, %s, %s, %s, %s)"
        cursor.execute(query, (data['user_id'], data['first_name'], data['last_name'], data['phone_number'], data['city']))
        
        conn.commit()
        cursor.close()
        conn.close()
        return jsonify({"status": "success", "message": "Contact added!"}), 201
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5050, debug=True)