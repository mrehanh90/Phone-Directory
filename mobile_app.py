import flet as ft
import requests

BASE_URL = "http://127.0.0.1:5050"

def main(page: ft.Page):
    page.title = "Smart Directory"
    page.window_width = 400
    page.window_height = 700
    page.theme_mode = ft.ThemeMode.LIGHT

    # --- UI Elements for Login Screen ---
    app_title = ft.Text("Smart Directory", size=32, weight=ft.FontWeight.BOLD, color=ft.Colors.BLUE_700)
    username_input = ft.TextField(label="Username", width=300, prefix_icon=ft.Icons.PERSON)
    password_input = ft.TextField(label="Password", width=300, password=True, can_reveal_password=True, prefix_icon=ft.Icons.LOCK)
    
    # --- The Login Logic ---
    def login_clicked(e):
        try:
            # FIX: Send BOTH username and password to the API
            response = requests.post(f"{BASE_URL}/api/login", json={
                "username": username_input.value,
                "password": password_input.value
            })
            
            if response.status_code == 200:
                user_id = response.json()['user_id']
                page.snack_bar = ft.SnackBar(ft.Text("Welcome back!"))
                page.snack_bar.open = True
                load_dashboard(user_id)
            else:
                # FIX: Show error message if API rejects the login
                page.snack_bar = ft.SnackBar(ft.Text("Invalid username or password.", color=ft.Colors.RED))
                page.snack_bar.open = True
                page.update()
                
        except requests.exceptions.ConnectionError:
            page.snack_bar = ft.SnackBar(ft.Text("Cannot connect to server!", color=ft.Colors.RED))
            page.snack_bar.open = True
            page.update()

    login_button = ft.ElevatedButton("Login", width=300, bgcolor=ft.Colors.BLUE_700, color=ft.Colors.WHITE, on_click=login_clicked)

    # --- NEW: Function to show/reset the login screen ---
    def show_login_screen(e=None):
        page.clean()
        page.vertical_alignment = ft.MainAxisAlignment.CENTER
        page.horizontal_alignment = ft.CrossAxisAlignment.CENTER
        
        # Clear fields so the next person's data doesn't sit there
        username_input.value = ""
        password_input.value = ""
        
        page.add(app_title, ft.Container(height=40), username_input, password_input, ft.Container(height=20), login_button)
        page.update()

    # --- The Dashboard / Contacts Screen ---
    def load_dashboard(user_id):
        page.clean()
        page.vertical_alignment = ft.MainAxisAlignment.START
        page.horizontal_alignment = ft.CrossAxisAlignment.CENTER
        
        # Add Contact Popup Form
        new_fname = ft.TextField(label="First Name")
        new_lname = ft.TextField(label="Last Name")
        new_phone = ft.TextField(label="Phone Number")
        new_city = ft.TextField(label="City")

        def save_contact(e):
            data = {"user_id": user_id, "first_name": new_fname.value, "last_name": new_lname.value, "phone_number": new_phone.value, "city": new_city.value}
            res = requests.post(f"{BASE_URL}/api/add_contact", json=data)
            
            if res.status_code == 201:
                page.pop_dialog()
                page.snack_bar = ft.SnackBar(ft.Text("Contact Added Successfully!"))
                page.snack_bar.open = True
                load_dashboard(user_id) 
            page.update()

        add_dialog = ft.AlertDialog(
            title=ft.Text("Add New Contact"),
            content=ft.Column([new_fname, new_lname, new_phone, new_city], tight=True),
            actions=[
                ft.TextButton("Cancel", on_click=lambda e: page.pop_dialog()), 
                ft.ElevatedButton("Save", on_click=save_contact, bgcolor=ft.Colors.BLUE_700, color=ft.Colors.WHITE)
            ]
        )

        def open_add_dialog(e):
            new_fname.value = new_lname.value = new_phone.value = new_city.value = ""
            page.show_dialog(add_dialog)

        page.floating_action_button = ft.FloatingActionButton(icon=ft.Icons.ADD, bgcolor=ft.Colors.BLUE_700, on_click=open_add_dialog)

        # FIX: Added the Logout Button (ft.IconButton) to the top right of the App Bar
        page.add(ft.AppBar(
            title=ft.Text("My Contacts"), 
            bgcolor=ft.Colors.BLUE_700, 
            color=ft.Colors.WHITE,
            actions=[
                ft.IconButton(ft.Icons.LOGOUT, icon_color=ft.Colors.WHITE, on_click=show_login_screen)
            ]
        ))

        response = requests.get(f"{BASE_URL}/api/contacts/{user_id}")
        if response.status_code == 200:
            contacts = response.json()['contacts']
            contacts_list = ft.ListView(expand=True, spacing=10, padding=20)
            
            for c in contacts:
                contacts_list.controls.append(
                    ft.ListTile(
                        leading=ft.Icon(ft.Icons.ACCOUNT_CIRCLE, size=40, color=ft.Colors.BLUE_500),
                        title=ft.Text(f"{c['first_name']} {c['last_name']}", weight=ft.FontWeight.BOLD),
                        subtitle=ft.Text(f"📞 {c['phone_number']} • 📍 {c['city']}"),
                        bgcolor=ft.Colors.GREY_100
                    )
                )
            page.add(contacts_list)
            page.add(ft.Text("Designed by Rehan", size=12, color=ft.Colors.GREY_500, italic=True))
            
        page.update()

    # --- Start the App by calling the login screen function ---
    show_login_screen()

if __name__ == "__main__":
    ft.run(main)