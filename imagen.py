import os
import subprocess
import time
import webbrowser
import tkinter as tk
import requests
import re
import numpy as np

from pathlib import Path
from collections import Counter
from tkinter import messagebox
from bs4 import BeautifulSoup
from wordcloud import WordCloud, ImageColorGenerator
from PIL import Image, ImageTk, ImageFilter

try:
    import pyautogui
except ImportError:
    pyautogui = None

RUTA_IMAGEN = Path(__file__).with_name("imagen.png")


PALABRAS_IGNORADAS = {
    "para", "como", "pero", "porque", "cuando", "donde",
    "desde", "hasta", "sobre", "entre", "tambien", "esto",
    "esta", "este", "tiene", "puede", "ser", "son",
    "fue", "han", "hay", "del", "las", "los", "una",
    "uno", "por", "con", "sin", "que", "mas", "muy",
    "sus", "nos", "les", "despues", "antes",
    "the", "and", "for", "with", "from", "this"
}


def abrir_url(browser_url):
    try:
        subprocess.Popen(["firefox", browser_url], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return True
    except Exception:
        try:
            webbrowser.open(browser_url)
            return True
        except Exception:
            return False


def contar_palabras(url):
    respuesta = requests.get(
        url,
        headers={"User-Agent": "Mozilla/5.0"}
    )
    soup = BeautifulSoup(respuesta.text, "html.parser")
    
    for elemento in soup(["script", "style", "nav", "footer"]):
        elemento.decompose()
        
    texto = soup.get_text(separator=" ")
    
    palabras = re.findall(
        r"[a-záéíóúüñ]+",
        texto.lower()
    )
    
    palabras = [
        palabra for palabra in palabras
        if len(palabra) > 2
        and palabra not in PALABRAS_IGNORADAS
    ]
    return Counter(palabras)

class NubeDePalabras:
    def __init__(self, ventana):
        self.ventana = ventana
        self.ventana.title("Nube de palabras + automatización")
        self.ventana.geometry("1100x930")

        self.email_var = tk.StringVar(value=os.environ.get("GMAIL_EMAIL", ""))
        self.password_var = tk.StringVar(value="")

        self.imagen_pil = Image.open(RUTA_IMAGEN).convert("RGB")
        self.imagen = ImageTk.PhotoImage(self.imagen_pil)

        self.ancho, self.alto = self.imagen_pil.size

        frame_web = tk.LabelFrame(ventana, text="1) Analizar página web", padx=10, pady=10)
        frame_web.pack(fill="x", padx=10, pady=(10, 5))

        tk.Label(frame_web, text="Ingresa el enlace de la pagina web:").pack(anchor="w")
        self.entrada_url = tk.Entry(frame_web, width=100)
        self.entrada_url.pack(fill="x", pady=(5, 10))
        self.entrada_url.insert(0, "")

        tk.Button(
            frame_web,
            text="Generar nube de palabras",
            command=self.dibujar_nube
        ).pack(anchor="e")

        frame_auto = tk.LabelFrame(ventana, text="2) Automatización Gmail (segura)", padx=10, pady=10)
        frame_auto.pack(fill="x", padx=10, pady=5)

        tk.Label(frame_auto, text="Correo Gmail:").pack(anchor="w")
        self.email_entry = tk.Entry(frame_auto, textvariable=self.email_var, width=60)
        self.email_entry.pack(fill="x", pady=(3, 8))

        tk.Label(frame_auto, text="Contraseña (solo para escribir en el navegador al pulsar el botón):").pack(anchor="w")
        self.password_entry = tk.Entry(frame_auto, textvariable=self.password_var, width=60, show="*")
        self.password_entry.pack(fill="x", pady=(3, 8))

        row_auto = tk.Frame(frame_auto)
        row_auto.pack(fill="x")
        tk.Button(row_auto, text="Abrir Gmail", command=self.abrir_gmail).pack(side="left", padx=(0, 8))
        tk.Button(row_auto, text="Autocompletar login", command=self.autocompletar_login_gmail).pack(side="left")

        self.canvas = tk.Canvas(
            ventana,
            width=self.ancho,
            height=self.alto,
            bg="white"
        )
        self.canvas.pack(pady=10)
        self.mostrar_imagen()

    def mostrar_imagen(self):
        self.canvas.delete("all")
        self.canvas.create_image(
            0, 0,
            image=self.imagen,
            anchor="nw"
        )

    def abrir_gmail(self):
        url = "https://mail.google.com/"
        if abrir_url(url):
            messagebox.showinfo("Gmail", "Se abrió Gmail en el navegador.")
        else:
            messagebox.showwarning("Gmail", "No se pudo abrir la página, abre manualmente: https://mail.google.com/")

    def autocompletar_login_gmail(self):
        if pyautogui is None:
            messagebox.showerror(
                "Dependencia faltante",
                "Instala pyautogui para usar la automatización del teclado."
            )
            return

        email = (os.environ.get("GMAIL_EMAIL") or self.email_var.get()).strip()
        password = (os.environ.get("GMAIL_PASSWORD") or self.password_var.get()).strip()

        if not email or not password:
            messagebox.showwarning(
                "Faltan datos",
                "Escribe el correo y la contraseña o configúralos como variables de entorno."
            )
            return

        self.abrir_gmail()
        time.sleep(4)
        messagebox.showinfo(
            "Autocompletar",
            "Enfoca la ventana del navegador y pulsa Aceptar para que la automatización escriba el correo y la contraseña."
        )

        pyautogui.press("tab")
        pyautogui.write(email, interval=0.08)
        pyautogui.press("tab")
        pyautogui.write(password, interval=0.08)
        pyautogui.press("enter")

    def crear_mascara(self):
        gris = self.imagen_pil.convert("L")
        gris_dilatado = gris.filter(ImageFilter.MaxFilter(size=7))
        mascara = np.array(gris_dilatado)
        
        
        return np.where(mascara > 210, 255, 0).astype(np.uint8)

  
    def dibujar_nube(self):
        url = self.entrada_url.get()
        conteo = contar_palabras(url)
        
        frecuencias = dict(conteo.most_common(350))
        mascara = self.crear_mascara()

        
        imagen_array = np.array(self.imagen_pil)
        generador_color = ImageColorGenerator(imagen_array)

        
        nube = WordCloud(
            background_color="white",
            mask=mascara,
            max_words=350,
            max_font_size=45,       
            min_font_size=4,
            collocations=False,
            prefer_horizontal=0.85,
            relative_scaling=0.3,
            color_func=generador_color,
            random_state=42,
            margin=1
        )
        
        nube.generate_from_frequencies(frecuencias)
        
        imagen_final_pil = nube.to_image().convert("RGB")
        
        
        array_original = np.array(self.imagen_pil)
        array_resultado = np.array(imagen_final_pil)
        
        mascara_blanca = np.all(array_original > 220, axis=-1)
        array_resultado[mascara_blanca] = [255, 255, 255]
        
        
        imagen_resultado_final = Image.fromarray(array_resultado)
        self.imagen_resultado = ImageTk.PhotoImage(imagen_resultado_final)
        
        self.canvas.delete("all")
        self.canvas.create_image(
            0, 0,
            image=self.imagen_resultado,
            anchor="nw"
        )

if __name__ == "__main__":
    ventana = tk.Tk()
    aplicacion = NubeDePalabras(ventana)
    ventana.mainloop()