import tkinter as tk
import re
import numpy as np
import os
from pathlib import Path
from collections import Counter
from bs4 import BeautifulSoup
from wordcloud import WordCloud, ImageColorGenerator
from PIL import Image, ImageTk, ImageFilter


from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time

RUTA_IMAGEN = Path(__file__).with_name("imagen.png")


GITHUB_USER = os.getenv("GITHUB_USER", "l231080080@iztapalapa.tecnm.mx")
GITHUB_PASS = os.getenv("GITHUB_PASS", "ISC23800")


PALABRAS_IGNORADAS = {
    "para", "como", "pero", "porque", "cuando", "donde",
    "desde", "hasta", "sobre", "entre", "tambien", "esto",
    "esta", "este", "tiene", "puede", "ser", "son",
    "fue", "han", "hay", "del", "las", "los", "una",
    "uno", "por", "con", "sin", "que", "mas", "muy",
    "sus", "nos", "les", "despues", "antes",
    "the", "and", "for", "with", "from", "this", "that",
    "you", "are", "your", "not", "can", "our", "all", "has",
    "git", "github", "commit", "branch", "main", "master",
    "file", "files", "code", "repository", "readme", "license",
    "use", "using", "sistema", "control", "asistencias", "project"
}

def automatizar_login_y_repo_especifico():
   
    options = webdriver.ChromeOptions()
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
  
    
    driver = webdriver.Chrome(options=options)
    texto_total = ""
    
    try:
      
        driver.get("https://github.com/login")
        
        
        input_user = WebDriverWait(driver, 15).until(
            EC.presence_of_element_located((By.ID, "login_field"))
        )
        input_user.clear()
        input_user.send_keys(GITHUB_USER)
        
        
        input_pass = driver.find_element(By.ID, "password")
        input_pass.clear()
        input_pass.send_keys(GITHUB_PASS)
        
        
        driver.find_element(By.NAME, "commit").click()
        
        
        time.sleep(3)
        
        
        print("Navegando al repositorio de asistencia...")
        driver.get("https://github.com/ZaidTec/sistema-control-asistencias")
        
        
        markdown_element = WebDriverWait(driver, 20).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "article.markdown-body"))
        )
        
       
        driver.execute_script("arguments[0].style.border = '5px solid #ff5722';", markdown_element)
        driver.execute_script("arguments[0].style.backgroundColor = '#fff3e0';", markdown_element)
        time.sleep(1)
        
        
        print("Recorriendo visualmente el texto del README...")
        for i in range(1, 6):
            driver.execute_script(f"window.scrollBy(0, {i * 150});")
            time.sleep(0.6)
            
        time.sleep(1) 

        cuerpo_html = driver.page_source
        soup = BeautifulSoup(cuerpo_html, "html.parser")
        
        for elemento in soup(["script", "style", "nav", "footer", "header", "aside"]):
            elemento.decompose()
            
        texto_total = soup.get_text(separator=" ")
        
    except Exception as e:
        print(f"Error durante el proceso automatizado en GitHub: {e}")
    finally:
        driver.quit()
        
    return texto_total

def contar_palabras_texto(texto):
    palabras = re.findall(r"[a-záéíóúüña-zA-Z]+", texto.lower())
    return Counter([
        p for p in palabras
        if len(p) > 3 and p not in PALABRAS_IGNORADAS
    ])

class NubeDePalabrasRepoZaid:
    def __init__(self, ventana):
        self.ventana = ventana
        self.ventana.title("Nube de palabras - GitHub (ZaidTec Repo Visual)")
        self.ventana.geometry("1000x900")

        self.imagen_pil = Image.open(RUTA_IMAGEN).convert("RGB")
        self.imagen = ImageTk.PhotoImage(self.imagen_pil)
        self.ancho, self.alto = self.imagen_pil.size
        
        tk.Label(
            ventana, 
            text="Automatización Visual: Login, resaltado y recorrido del README de ZaidTec",
            font=("Arial", 11, "bold")
        ).pack(anchor="w", padx=10, pady=10)
        
        tk.Button(
            ventana,
            text="Ejecutar Automatización Visual y Generar Nube",
            command=self.ejecutar_proceso,
            bg="#24292e", fg="white", font=("Arial", 11, "bold")
        ).pack(fill="x", padx=10, pady=5)
        
        self.canvas = tk.Canvas(ventana, width=self.ancho, height=self.alto, bg="white")
        self.canvas.pack(pady=10)
        self.mostrar_imagen()

    def mostrar_imagen(self):
        self.canvas.delete("all")
        self.canvas.create_image(0, 0, image=self.imagen, anchor="nw")

    def crear_mascara(self):
        gris = self.imagen_pil.convert("L")
        gris_dilatado = gris.filter(ImageFilter.MaxFilter(size=7))
        mascara = np.array(gris_dilatado)
        return np.where(mascara > 210, 255, 0).astype(np.uint8)

    def ejecutar_proceso(self):
        texto_extraido = automatizar_login_y_repo_especifico()
        
        if not texto_extraido.strip():
            print("No se pudo extraer texto del repositorio.")
            return

        conteo = contar_palabras_texto(texto_extraido)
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
        
        self.imagen_resultado = ImageTk.PhotoImage(Image.fromarray(array_resultado))
        self.canvas.delete("all")
        self.canvas.create_image(0, 0, image=self.imagen_resultado, anchor="nw")

if __name__ == "__main__":
    ventana = tk.Tk()
    aplicacion = NubeDePalabrasRepoZaid(ventana)
    ventana.mainloop()