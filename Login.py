import tkinter as tk
from tkinter import ttk
import Client as Client

class login():
    def __init__(self):
        self.win=tk.Tk()
        self.win.title("Employee Portal")
        self.enterusername()
        self.enterpassword()
        self.loginbutton()

# entering username
    def enterusername(self):
        username=tk.StringVar()
        ttk.Label(self.win, text="Username").grid(column=0, row=0)
        self.username=ttk.Entry(self.win, width=20, textvariable=username)
        self.username.grid(column=1, row=0, sticky='W')

#function for password
    def enterpassword(self):
        password= tk.StringVar()
        ttk.Label(self.win, text="Password").grid(column=0, row=1)
        self.password = ttk.Entry(self.win, width=20, textvariable=password)
        self.password.grid(column=1, row=1, sticky='W')


# function that display login button
    def loginbutton(self):
        login=ttk.Button(self.win,text="Login", command=self.loginaction)
        login.grid(column=0, row=3, columnspan=2)

    def loginaction(self):
        recvpassword=self.password.get()
        recvusername=self.username.get()

        # Call Client directly. Client will handle authentication via network.
        client=Client.clientcode()
        
        # We need to know if login succeeded to close the window.
        # Modified Client.clientcodemain to return value
        success = client.clientcodemain(recvusername,recvpassword)
        
        if success:
             self.win.withdraw() # Hide login window if successful
        else:
             print("Login failed") # Ideally show a popup here

#function that quits the tkinter module
    def _quit(self):
        self.win.quit()
        self.win.destroy()
        exit()

if __name__ == "__main__":
    log=login()
    log.win.mainloop()
