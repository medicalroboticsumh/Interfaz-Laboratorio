# librerias estandar
from tkinter import *
from tkinter import ttk, font
import PIL.Image #para importar imagenes. Es el paquete pillow
import PIL.ImageTk
import getpass #para la contraseña
from tkinter import messagebox as mb
# sys.path.append(".")

# librerias propias
from mruMainInterface import guiMain


class guiAcceso():
    def __init__(self):
        self.raiz = Tk()
        self.raiz.title("Interfaz de acceso")
        self.raiz.configure(bg='beige')

        self.raiz.resizable(width=True, height=True)
        self.raiz.geometry('500x320')
        self.raiz.minsize(500, 320)
        #self.raiz.maxsize(300, 200)
        fuente = font.Font(family="gothic", size=12, weight='bold')
        fuente1 = font.Font(family="gothic", size=16, weight='bold')

        # Labels
        img1 = PIL.Image.open("./images/logo_umh2.png")
        logoUmh = PIL.ImageTk.PhotoImage(img1)
        img2 = PIL.Image.open("./images/logo_mru.png")
        logoMru = PIL.ImageTk.PhotoImage(img2)


        self.etiq0 = ttk.Label(self.raiz, text="Surgical Lab - UMH", font=fuente1, padding=(15, 25))
        self.imagen1 = ttk.Label(self.raiz, image=logoMru, anchor="center")
        self.imagen2 = ttk.Label(self.raiz, image=logoUmh, anchor="center")
        self.etiq1 = ttk.Label(self.raiz, text="Usuario:", font=fuente, padding=(5, 5), anchor='w')
        self.etiq2 = ttk.Label(self.raiz, text="Contraseña:", font=fuente, padding=(5, 5), anchor='w')
        self.separ1 = ttk.Separator(self.raiz, orient="horizontal")

        # textboxes

        self.usuario = StringVar()
        self.clave = StringVar()
        self.usuario.set(getpass.getuser())
        self.ctext1 = ttk.Entry(self.raiz, textvariable=self.usuario, width=30)
        self.ctext2 = ttk.Entry(self.raiz, textvariable=self.clave, show="*", width=30)

        # buttons
        self.boton1 = ttk.Button(self.raiz, text="Aceptar", padding=(5, 5), command=self.aceptar)
        self.boton2 = ttk.Button(self.raiz, text="Cancelar", padding=(5, 5), command=quit)

        # grid columns=3 rows=6.

        ''' el grid interior '''
        self.imagen1.grid(column=0, row=1)
        self.etiq0.grid(column=1, row=1)
        self.imagen2.grid(column=2, row=1)
        self.separ1.grid(column=0, row=2, columnspan=3)
        self.etiq1.grid(column=0, row=3, sticky="e")
        self.ctext1.grid(column=1, row=3, columnspan=2)
        self.etiq2.grid(column=0, row=4, sticky="e")
        self.ctext2.grid(column=1, row=4, columnspan=2)
        self.separ1.grid(column=0, row=5, columnspan=3)
        self.boton1.grid(column=1, row=6)
        self.boton2.grid(column=2, row=6)

        # establece el foco y control loop
        self.ctext2.focus_set()
        self.raiz.mainloop()

    def aceptar(self):
        if self.clave.get() == 'medicalrobotics':
            self.raiz.destroy()

            theGui = guiMain()
            if theGui == 0:
                print("Acceso permitido")
                print("Usuario:   ", self.ctext1.get())
                print("Contraseña:", self.ctext2.get())
        else:
            mb.showwarning("Informacion", "Clave no correcta, vuelva a intentarlo")
            print("Acceso denegado")
            self.clave.set("")
            self.ctext2.focus_set()

def center_window(window):
    window.update_idletasks()
    width = window.winfo_width()
    height = window.winfo_height()
    screen_width = window.winfo_screenwidth()
    screen_height = window.winfo_screenheight()
    x = (screen_width - width) // 2
    y = (screen_height - height) // 2
    window.geometry(f"{width}x{height}+{x}+{y}")


def main():
    accesoApp = guiAcceso()
    center_window(accesoApp.raiz)
    return 0


if __name__ == '__main__':
    main()