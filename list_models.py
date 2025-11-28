import google.generativeai as genai
import sqlite3
import os

def get_api_key():
    try:
        conn = sqlite3.connect("nic_app.db")
        cursor = conn.cursor()
        cursor.execute("SELECT api_key FROM settings WHERE id=1")
        result = cursor.fetchone()
        conn.close()
        if result and result[0]:
            return result[0]
    except Exception as e:
        print(f"Error reading database: {e}")
    return None

def list_models():
    api_key = get_api_key()
    if not api_key:
        print("No API Key found in database. Please run the app and save your key first.")
        return

    print(f"Using API Key: {api_key[:5]}...{api_key[-5:]}")
    genai.configure(api_key=api_key)

    print("\nAvailable Models:")
    print("-" * 40)
    try:
        for m in genai.list_models():
            if 'generateContent' in m.supported_generation_methods:
                print(f"- {m.name}")
                print(f"  Display Name: {m.display_name}")
                print(f"  Description: {m.description[:100]}...")
                print("-" * 40)
    except Exception as e:
        print(f"Error listing models: {e}")

if __name__ == "__main__":
    list_models()
