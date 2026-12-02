import tkinter as tk
import requests
import re
import numpy as np

from pathlib import Path
from collections import Counter
from bs4 import BeautifulSoup
from wordcloud import WordCloud, ImageColorGenerator
from PIL import Image, ImageTk, ImageFilter

RUTA_IMAGEN = Path(__file__).with_name("imagen.png")

# Palabras que no queremos contar
PALABRAS_IGNORADAS = {
    "para", "como", "pero", "porque", "cuando", "donde",
    "desde", "hasta", "sobre", "entre", "tambien", "esto",
    "esta", "este", "tiene", "puede", "ser", "son",
    "fue", "han", "hay", "del", "las", "los", "una",
    "uno", "por", "con", "sin", "que", "mas", "muy",
    "sus", "nos", "les", "despues", "antes",
    "the", "and", "for", "with", "from", "this"
}

# Obtener palabras de la pagina web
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
        self.ventana.title("Nube de palabras desde pagina web")
        self.ventana.geometry("1000x850")

        # Cargar imagen original
        self.imagen_pil = Image.open(RUTA_IMAGEN).convert("RGB")
        self.imagen = ImageTk.PhotoImage(self.imagen_pil)
        
        self.ancho, self.alto = self.imagen_pil.size
        
        # Crear controles
        tk.Label(
            ventana,
            text="Ingresa el enlace de la pagina web:"
        ).pack(anchor="w", padx=10)
        
        self.entrada_url = tk.Entry(ventana, width=100)
        self.entrada_url.pack(fill="x", padx=10, pady=5)
        self.entrada_url.insert(0, "")
        
        tk.Button(
            ventana,
            text="Generar nube de palabras",
            command=self.dibujar_nube
        ).pack(anchor="e", padx=10)
        
        # Area para mostrar la imagen
        self.canvas = tk.Canvas(
            ventana,
            width=self.ancho,
            height=self.alto,
            bg="white"
        )
        self.canvas.pack(pady=10)
        self.mostrar_imagen()

    # Mostrar imagen original
    def mostrar_imagen(self):
        self.canvas.delete("all")
        self.canvas.create_image(
            0, 0,
            image=self.imagen,
            anchor="nw"
        )

    # Crear máscara engrosando las líneas blancas para separar formas
    def crear_mascara(self):
        gris = self.imagen_pil.convert("L")
        # MaxFilter engrosa las zonas claras (líneas blancas) para evitar que las palabras crucen fronteras
        gris_dilatado = gris.filter(ImageFilter.MaxFilter(size=7))
        mascara = np.array(gris_dilatado)
        
        # 255 = fondo blanco / líneas divisorias (se ignoran)
        # 0 = zonas de color (se rellenan con palabras)
        return np.where(mascara > 210, 255, 0).astype(np.uint8)

    # Generar nube de palabras
    def dibujar_nube(self):
        url = self.entrada_url.get()
        conteo = contar_palabras(url)
        
        frecuencias = dict(conteo.most_common(350))
        mascara = self.crear_mascara()

        # Generador de color exacto según los píxeles de la imagen original
        imagen_array = np.array(self.imagen_pil)
        generador_color = ImageColorGenerator(imagen_array)

        # Ajuste de tamaño de fuente moderado para caber en la curva de la luna
        nube = WordCloud(
            background_color="white",
            mask=mascara,
            max_words=350,
            max_font_size=45,       # Tamaño ideal para delinear formas cerradas como la luna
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
        
        # Superponer las líneas blancas originales sobre el resultado para un acabado limpio
        array_original = np.array(self.imagen_pil)
        array_resultado = np.array(imagen_final_pil)
        
        # Detectar zonas blancas originales (marco y líneas de contorno)
        mascara_blanca = np.all(array_original > 220, axis=-1)
        array_resultado[mascara_blanca] = [255, 255, 255]
        
        # Convertir a PhotoImage para Tkinter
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