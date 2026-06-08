import requests
import json

BASE_URL = "http://127.0.0.1:5050"

print("--- STEP 1: Testing Login ---")
login_response = requests.post(f"{BASE_URL}/api/login", json={"username": "admin"})

if login_response.status_code == 200:
    data = login_response.json()
    user_id = data['user_id']
    print(f"✅ Login Success! The API says Admin is User ID #{user_id}\n")
    
    print("--- STEP 2: Fetching Contacts ---")
    contacts_response = requests.get(f"{BASE_URL}/api/contacts/{user_id}")
    
    # NEW: Check if the server actually succeeded before trying to read JSON
    if contacts_response.status_code == 200:
        formatted_data = json.dumps(contacts_response.json(), indent=4)
        print(formatted_data)
    else:
        print(f"❌ Server crashed with Status Code: {contacts_response.status_code}")
        print("Here is what the server said:")
        print(contacts_response.text) # This will print the raw error message!
    
else:
    print("❌ Login Failed!")
    print(login_response.text)