"""
Admin Setup Script for Prompt Engineering Game
Run this script to set up or change admin credentials
"""

import hashlib
import getpass
import json
import os

def create_admin_credentials():
    print("=" * 50)
    print("  Prompt Engineering Game - Admin Setup")
    print("=" * 50)
    print()
    
    # Get credentials
    while True:
        username = input("Enter admin username: ").strip()
        if username:
            break
        print("Username cannot be empty!")
    
    while True:
        password = getpass.getpass("Enter admin password: ")
        password_confirm = getpass.getpass("Confirm admin password: ")
        
        if password != password_confirm:
            print("Passwords don't match! Try again.")
            continue
        
        if len(password) < 6:
            print("Password must be at least 6 characters!")
            continue
        
        break
    
    # Hash password
    password_hash = hashlib.sha256(password.encode()).hexdigest()
    
    # Save credentials
    credentials = {
        'username': username,
        'password_hash': password_hash
    }
    
    with open('admin_credentials.json', 'w') as f:
        json.dump(credentials, f, indent=2)
    
    print()
    print("✅ Admin credentials saved successfully!")
    print(f"   Username: {username}")
    print()
    print("⚠️  IMPORTANT: Update app.py to load these credentials")
    print("   Add this code at the top of app.py:")
    print()
    print("   # Load admin credentials")
    print("   try:")
    print("       with open('admin_credentials.json', 'r') as f:")
    print("           ADMIN_CREDENTIALS = json.load(f)")
    print("   except FileNotFoundError:")
    print("       # Fallback to defaults")
    print("       ADMIN_CREDENTIALS = {")
    print("           'username': 'admin',")
    print("           'password_hash': hashlib.sha256('admin123'.encode()).hexdigest()")
    print("       }")
    print()
    print("=" * 50)

def show_current_admin():
    """Show current admin credentials (if exists)"""
    if os.path.exists('admin_credentials.json'):
        with open('admin_credentials.json', 'r') as f:
            creds = json.load(f)
        print()
        print("Current Admin Username:", creds['username'])
        print()
    else:
        print()
        print("No custom admin credentials found.")
        print("Default credentials: username='admin', password='admin123'")
        print()

def main():
    while True:
        print()
        print("1. Create/Update Admin Credentials")
        print("2. Show Current Admin")
        print("3. Exit")
        print()
        
        choice = input("Select option (1-3): ").strip()
        
        if choice == '1':
            create_admin_credentials()
        elif choice == '2':
            show_current_admin()
        elif choice == '3':
            print("Goodbye!")
            break
        else:
            print("Invalid option!")

if __name__ == '__main__':
    main()
