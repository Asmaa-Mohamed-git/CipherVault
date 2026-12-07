import customtkinter as ctk
from tkinter import messagebox
from auth import register_user, authenticate_user
from ciphers import rail_fence_encrypt, rail_fence_decrypt, mono_encrypt, mono_decrypt, is_valid_mono_key

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class SecureVaultApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("SecureVault | Password & Message Security")
        self.geometry("1000x680")
        self.minsize(850, 600)
        self.current_user = None
        self.show_login()

    def clear(self):
        for widget in self.winfo_children():
            widget.destroy()

    def page_title(self, parent, title, subtitle=""):
        ctk.CTkLabel(parent, text=title, font=ctk.CTkFont(size=30, weight="bold")).pack(pady=(12, 4))
        if subtitle:
            ctk.CTkLabel(parent, text=subtitle, text_color="#A7A9B5",
                         font=ctk.CTkFont(size=13)).pack(pady=(0, 20))

    def show_login(self):
        self.current_user = None
        self.clear()
        outer = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")
        outer.pack(expand=True, fill="both")
        card = ctk.CTkFrame(outer, width=430, corner_radius=18)
        card.place(relx=0.5, rely=0.5, anchor="center")
        card.pack_propagate(False)
        card.configure(height=500)
        self.page_title(card, "SecureVault", "Your password and message security workspace")

        self.login_username = ctk.CTkEntry(card, width=320, height=42, placeholder_text="Username")
        self.login_username.pack(pady=10)
        self.login_password = ctk.CTkEntry(card, width=320, height=42, placeholder_text="Password", show="•")
        self.login_password.pack(pady=10)

        ctk.CTkButton(card, text="Login", width=320, height=42, command=self.login).pack(pady=(22, 10))
        ctk.CTkLabel(card, text="New to SecureVault?").pack(pady=(18, 4))
        ctk.CTkButton(card, text="Create an account", width=220, fg_color="transparent",
                      border_width=1, command=self.show_register).pack(pady=6)

    def show_register(self):
        self.clear()
        outer = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")
        outer.pack(expand=True, fill="both")
        card = ctk.CTkFrame(outer, width=450, height=550, corner_radius=18)
        card.place(relx=0.5, rely=0.5, anchor="center")
        card.pack_propagate(False)
        self.page_title(card, "Create Account", "Your password is stored as a salted hash")

        self.reg_username = ctk.CTkEntry(card, width=330, height=42, placeholder_text="Choose a username")
        self.reg_username.pack(pady=10)
        self.reg_password = ctk.CTkEntry(card, width=330, height=42, placeholder_text="Choose a password", show="•")
        self.reg_password.pack(pady=10)
        self.reg_confirm = ctk.CTkEntry(card, width=330, height=42, placeholder_text="Confirm password", show="•")
        self.reg_confirm.pack(pady=10)

        ctk.CTkButton(card, text="Register", width=330, height=42, command=self.register).pack(pady=(24, 10))
        ctk.CTkButton(card, text="Back to Login", width=200, fg_color="transparent",
                      border_width=1, command=self.show_login).pack(pady=8)

    def register(self):
        username = self.reg_username.get().strip()
        password = self.reg_password.get()
        confirm = self.reg_confirm.get()
        if not username or not password or not confirm:
            messagebox.showwarning("Missing information", "Please fill in all fields.")
            return
        if password != confirm:
            messagebox.showerror("Password mismatch", "The passwords do not match.")
            return
        if len(password) < 8:
            messagebox.showwarning("Weak password", "Use a password with at least 8 characters.")
            return
        ok, message = register_user(username, password)
        if ok:
            messagebox.showinfo("Success", message)
            self.show_login()
        else:
            messagebox.showerror("Registration failed", message)

    def login(self):
        username = self.login_username.get().strip()
        password = self.login_password.get()
        if not username or not password:
            messagebox.showwarning("Missing information", "Enter your username and password.")
            return
        if authenticate_user(username, password):
            self.current_user = username
            self.show_dashboard()
        else:
            messagebox.showerror("Login failed", "Invalid username or password.")

    def show_dashboard(self):
        self.clear()
        header = ctk.CTkFrame(self, corner_radius=0, height=76)
        header.pack(fill="x")
        header.pack_propagate(False)
        ctk.CTkLabel(header, text="SecureVault", font=ctk.CTkFont(size=24, weight="bold")).pack(side="left", padx=28)
        ctk.CTkLabel(header, text=f"Signed in as {self.current_user}",
                     text_color="#A7A9B5").pack(side="left", padx=10)
        ctk.CTkButton(header, text="Logout", width=100, command=self.show_login).pack(side="right", padx=24)

        content = ctk.CTkFrame(self, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=28, pady=22)
        ctk.CTkLabel(content, text="Encryption Workspace",
                     font=ctk.CTkFont(size=28, weight="bold")).pack(anchor="w")
        ctk.CTkLabel(content, text="Choose a classical cipher, enter your message, then encrypt or decrypt it.",
                     text_color="#A7A9B5").pack(anchor="w", pady=(4, 18))

        self.tabs = ctk.CTkTabview(content)
        self.tabs.pack(fill="both", expand=True)
        self.rail_tab = self.tabs.add("Rail Fence")
        self.mono_tab = self.tabs.add("Monoalphabetic")
        self.build_rail_tab()
        self.build_mono_tab()

    def build_result_box(self, parent):
        box = ctk.CTkTextbox(parent, height=130, wrap="word")
        box.pack(fill="both", expand=True, padx=20, pady=(8, 18))
        return box

    def build_rail_tab(self):
        tab = self.rail_tab
        ctk.CTkLabel(tab, text="Rail Fence Cipher", font=ctk.CTkFont(size=21, weight="bold")).pack(pady=(18, 5))
        ctk.CTkLabel(tab, text="A transposition cipher that writes text in a zigzag pattern.",
                     text_color="#A7A9B5").pack(pady=(0, 14))
        self.rail_input = ctk.CTkTextbox(tab, height=110, wrap="word")
        self.rail_input.pack(fill="x", padx=20, pady=8)
        self.rail_input.insert("1.0", "Enter your message here...")
        row = ctk.CTkFrame(tab, fg_color="transparent")
        row.pack(pady=8)
        ctk.CTkLabel(row, text="Number of rails:").pack(side="left", padx=8)
        self.rail_key = ctk.CTkEntry(row, width=100, placeholder_text="e.g. 3")
        self.rail_key.pack(side="left", padx=8)
        buttons = ctk.CTkFrame(tab, fg_color="transparent")
        buttons.pack(pady=8)
        ctk.CTkButton(buttons, text="Encrypt", command=lambda: self.run_rail(True)).pack(side="left", padx=8)
        ctk.CTkButton(buttons, text="Decrypt", fg_color="#555A75",
                      command=lambda: self.run_rail(False)).pack(side="left", padx=8)
        self.rail_output = self.build_result_box(tab)

    def run_rail(self, encrypt):
        try:
            rails = int(self.rail_key.get())
            if rails < 2:
                raise ValueError
        except ValueError:
            messagebox.showwarning("Invalid key", "Number of rails must be an integer greater than or equal to 2.")
            return
        text = self.rail_input.get("1.0", "end-1c")
        result = rail_fence_encrypt(text, rails) if encrypt else rail_fence_decrypt(text, rails)
        self.rail_output.delete("1.0", "end")
        self.rail_output.insert("1.0", result)

    def build_mono_tab(self):
        tab = self.mono_tab
        ctk.CTkLabel(tab, text="Monoalphabetic Substitution Cipher",
                     font=ctk.CTkFont(size=21, weight="bold")).pack(pady=(18, 5))
        ctk.CTkLabel(tab, text="Each English letter is replaced by a corresponding letter in your substitution key.",
                     text_color="#A7A9B5").pack(pady=(0, 14))
        self.mono_input = ctk.CTkTextbox(tab, height=105, wrap="word")
        self.mono_input.pack(fill="x", padx=20, pady=8)
        self.mono_key = ctk.CTkEntry(tab, height=40, placeholder_text="26-letter key, e.g. QWERTYUIOPASDFGHJKLZXCVBNM")
        self.mono_key.pack(fill="x", padx=20, pady=8)
        ctk.CTkLabel(tab, text="The key must contain every English letter exactly once.",
                     text_color="#A7A9B5").pack()
        buttons = ctk.CTkFrame(tab, fg_color="transparent")
        buttons.pack(pady=12)
        ctk.CTkButton(buttons, text="Encrypt", command=lambda: self.run_mono(True)).pack(side="left", padx=8)
        ctk.CTkButton(buttons, text="Decrypt", fg_color="#555A75",
                      command=lambda: self.run_mono(False)).pack(side="left", padx=8)
        self.mono_output = self.build_result_box(tab)

    def run_mono(self, encrypt):
        key = self.mono_key.get().strip()
        if not is_valid_mono_key(key):
            messagebox.showwarning("Invalid key", "Enter exactly 26 English letters with no duplicates.")
            return
        text = self.mono_input.get("1.0", "end-1c")
        result = mono_encrypt(text, key) if encrypt else mono_decrypt(text, key)
        self.mono_output.delete("1.0", "end")
        self.mono_output.insert("1.0", result)


if __name__ == "__main__":
    app = SecureVaultApp()
    app.mainloop()
