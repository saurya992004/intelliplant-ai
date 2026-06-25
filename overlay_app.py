import tkinter as tk
from tkinter import font
import urllib.request
import json
import threading

def on_enter(event):
    query = search_var.get()
    if not query.strip():
        return
    
    # Show loading
    result_text.config(state=tk.NORMAL)
    result_text.delete(1.0, tk.END)
    result_text.insert(tk.END, "Agent is thinking...")
    result_text.config(state=tk.DISABLED)
    
    # Expand window slightly
    root.geometry("700x400")
    
    # Run fetch in background
    threading.Thread(target=fetch_response, args=(query,), daemon=True).start()

def fetch_response(query):
    try:
        url = "http://localhost:8080/api/chat"
        data = json.dumps({"query": query}).encode("utf-8")
        req = urllib.request.Request(url, data=data, headers={'Content-Type': 'application/json'})
        
        with urllib.request.urlopen(req) as response:
            res_data = json.loads(response.read().decode())
            
            answer = res_data.get("response", "")
            confidence = res_data.get("confidence", 0)
            sources = ", ".join(res_data.get("sources", []))
            
            final_text = f"IntelliPlant AI (Confidence: {confidence}%)\n"
            final_text += "-" * 50 + "\n\n"
            final_text += answer + "\n\n"
            if sources:
                final_text += f"Sources: {sources}"
                
            update_ui(final_text)
    except Exception as e:
        update_ui(f"Error connecting to backend: {e}\nMake sure api_server.py is running on port 8080.")

def update_ui(text):
    result_text.config(state=tk.NORMAL)
    result_text.delete(1.0, tk.END)
    result_text.insert(tk.END, text)
    result_text.config(state=tk.DISABLED)

def close_app(event):
    root.destroy()

root = tk.Tk()
root.title("IntelliPlant Spotlight")

# Make it borderless and transparent
root.overrideredirect(True)
root.attributes("-alpha", 0.95)
root.attributes("-topmost", True)

# Dark theme colors
BG_COLOR = "#1e1e1e"
FG_COLOR = "#ffffff"
ACCENT_COLOR = "#06b6d4"

root.configure(bg=BG_COLOR)

# Center the window
window_width = 700
window_height = 80
screen_width = root.winfo_screenwidth()
screen_height = root.winfo_screenheight()
x_cordinate = int((screen_width/2) - (window_width/2))
y_cordinate = int((screen_height/3) - (window_height/2))
root.geometry(f"{window_width}x{window_height}+{x_cordinate}+{y_cordinate}")

# Search bar
search_var = tk.StringVar()
search_entry = tk.Entry(
    root, 
    textvariable=search_var, 
    font=("Segoe UI", 18), 
    bg="#2d2d2d", 
    fg=FG_COLOR, 
    insertbackground=FG_COLOR,
    relief=tk.FLAT
)
search_entry.pack(fill=tk.X, padx=20, pady=(20, 0), ipady=10)
search_entry.focus()

# Result text area (hidden initially until search)
result_text = tk.Text(
    root, 
    font=("Segoe UI", 12), 
    bg=BG_COLOR, 
    fg="#d4d4d4", 
    wrap=tk.WORD, 
    relief=tk.FLAT,
    state=tk.DISABLED
)
result_text.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

# Bindings
root.bind('<Return>', on_enter)
root.bind('<Escape>', close_app)

root.mainloop()
