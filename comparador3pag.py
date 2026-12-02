
import tkinter as tk
from tkinter import messagebox, scrolledtext
import threading
import re
import numpy as np

from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from urllib.parse import urlparse


# =====================================================
# 1. PALABRAS IGNORADAS
# =====================================================

IGNORADAS = {
    "para", "como", "pero", "porque", "cuando", "donde",
    "desde", "hasta", "sobre", "entre", "tambien", "esto",
    "esta", "este", "tiene", "puede", "ser", "son", "fue",
    "han", "hay", "del", "las", "los", "una", "uno",
    "por", "con", "sin", "que", "mas", "muy", "sus",
    "nos", "les", "despues", "antes", "todo", "todos",
    "cada", "cual", "quien", "dentro", "dicha",
    "the", "and", "for", "with", "from", "this",
    "that", "you", "are", "your", "not", "can",
    "our", "all", "has", "was", "were", "will"
}


# =====================================================
# 2. VALIDAR ENLACES
# =====================================================

def validar_url(url):

    url = url.strip()

    try:

        datos = urlparse(url)

        return (
            datos.scheme in ("http", "https")
            and bool(datos.netloc)
        )

    except Exception:

        return False


# =====================================================
# 3. EXTRAER TEXTO DE LAS PAGINAS WEB
# =====================================================

def extraer_texto(url):

    options = webdriver.ChromeOptions()

    options.add_argument("--headless=new")
    options.add_argument("--disable-gpu")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")

    driver = webdriver.Chrome(options=options)

    try:

        driver.get(url)

        WebDriverWait(driver, 20).until(
            EC.presence_of_element_located(
                (By.TAG_NAME, "body")
            )
        )

        # Obtener el codigo HTML de la pagina.

        html = driver.page_source

        # Procesar HTML con BeautifulSoup.

        soup = BeautifulSoup(
            html,
            "html.parser"
        )

        # Eliminar elementos innecesarios.

        for elemento in soup([
            "script",
            "style",
            "nav",
            "footer",
            "header",
            "aside",
            "noscript",
            "svg",
            "form"
        ]):

            elemento.decompose()

        # Buscar el contenido principal.

        contenido = soup.find("main")

        if contenido is None:

            contenido = soup.find("article")

        if contenido is None:

            contenido = soup.body

        if contenido is None:

            return ""

        texto = contenido.get_text(
            separator=" ",
            strip=True
        )

        return texto

    finally:

        driver.quit()


# =====================================================
# 4. LIMPIAR Y PROCESAR EL TEXTO
# =====================================================

def procesar_texto(texto):

    texto = texto.lower()

    # Extraer solamente palabras.

    palabras = re.findall(
        r"[a-záéíóúüñ]+",
        texto
    )

    # Eliminar palabras cortas e ignoradas.

    palabras_limpias = [

        palabra

        for palabra in palabras

        if len(palabra) > 2
        and palabra not in IGNORADAS

    ]

    return palabras_limpias


# =====================================================
# 5. ALGORITMO DE SIMILITUD DEL COSENO
# =====================================================

def calcular_similitud(palabras1, palabras2):

    # Crear vocabulario unico.

    vocabulario = sorted(
        set(palabras1 + palabras2)
    )

    # Crear vector binario de la pagina 1.

    vector1 = np.array([

        1 if palabra in palabras1 else 0

        for palabra in vocabulario

    ])

    # Crear vector binario de la pagina 2.

    vector2 = np.array([

        1 if palabra in palabras2 else 0

        for palabra in vocabulario

    ])

    # Calcular producto punto.

    producto_punto = np.dot(
        vector1,
        vector2
    )

    # Calcular magnitudes.

    magnitud1 = np.linalg.norm(vector1)

    magnitud2 = np.linalg.norm(vector2)

    # Calcular porcentaje.

    if magnitud1 == 0 or magnitud2 == 0:

        porcentaje = 0.0

    else:

        porcentaje = (

            producto_punto /
            (magnitud1 * magnitud2)

        ) * 100

    return {

        "vocabulario": vocabulario,

        "vector1": vector1,

        "vector2": vector2,

        "producto_punto": producto_punto,

        "magnitud1": magnitud1,

        "magnitud2": magnitud2,

        "porcentaje": porcentaje

    }


# =====================================================
# 6. INTERFAZ GRAFICA
# =====================================================

class ComparadorWeb:

    def __init__(self, root):

        self.root = root

        self.root.title(
            "Comparador de Similitud Web"
        )

        self.root.geometry("900x750")

        self.root.minsize(700, 600)

        # ---------------------------------------------
        # TITULO
        # ---------------------------------------------

        titulo = tk.Label(

            root,

            text="COMPARADOR DE SIMILITUD WEB",

            font=("Arial", 18, "bold"),

            fg="#24292e"

        )

        titulo.pack(pady=15)

        descripcion = tk.Label(

            root,

            text="Ingresa tres enlaces para extraer y comparar su contenido.",

            font=("Arial", 10)

        )

        descripcion.pack(pady=5)

        # ---------------------------------------------
        # ENTRADAS DE URL
        # ---------------------------------------------

        self.entradas = []

        for i in range(3):

            marco = tk.Frame(root)

            marco.pack(
                fill="x",
                padx=25,
                pady=8
            )

            etiqueta = tk.Label(

                marco,

                text=f"Página {i + 1}:",

                font=("Arial", 10, "bold"),

                width=12

            )

            etiqueta.pack(side="left")

            entrada = tk.Entry(

                marco,

                font=("Arial", 10)

            )

            entrada.pack(

                side="left",

                fill="x",

                expand=True

            )

            self.entradas.append(entrada)

        # ---------------------------------------------
        # BOTON DE EJECUCION
        # ---------------------------------------------

        self.boton = tk.Button(

            root,

            text="EXTRAER Y COMPARAR",

            command=self.iniciar,

            bg="#24292e",

            fg="white",

            font=("Arial", 11, "bold"),

            height=2

        )

        self.boton.pack(

            fill="x",

            padx=25,

            pady=15

        )

        # ---------------------------------------------
        # ESTADO
        # ---------------------------------------------

        self.estado = tk.Label(

            root,

            text="Esperando enlaces...",

            font=("Arial", 10),

            fg="blue"

        )

        self.estado.pack(pady=5)

        # ---------------------------------------------
        # RESULTADOS
        # ---------------------------------------------

        etiqueta_resultados = tk.Label(

            root,

            text="RESULTADOS DEL ANALISIS",

            font=("Arial", 12, "bold")

        )

        etiqueta_resultados.pack(pady=5)

        self.resultados = scrolledtext.ScrolledText(

            root,

            width=100,

            height=25,

            font=("Consolas", 9),

            wrap="word"

        )

        self.resultados.pack(

            fill="both",

            expand=True,

            padx=20,

            pady=10

        )


    # =================================================
    # 7. INICIAR AUTOMATIZACION
    # =================================================

    def iniciar(self):

        urls = [

            entrada.get().strip()

            for entrada in self.entradas

        ]

        # Verificar que existan tres enlaces.

        if not all(urls):

            messagebox.showerror(

                "Error",

                "Debes ingresar los tres enlaces."

            )

            return

        # Validar formato de enlaces.

        if not all(validar_url(url) for url in urls):

            messagebox.showerror(

                "Error",

                "Uno o mas enlaces no son validos. Usa http:// o https://."

            )

            return

        # Evitar enlaces repetidos.

        if len(set(urls)) != 3:

            messagebox.showerror(

                "Error",

                "Debes ingresar tres enlaces diferentes."

            )

            return

        self.boton.config(
            state="disabled"
        )

        self.resultados.delete(
            "1.0",
            tk.END
        )

        self.estado.config(

            text="Iniciando automatizacion...",

            fg="blue"

        )

        # Ejecutar en un hilo separado para
        # evitar congelar la ventana.

        hilo = threading.Thread(

            target=self.ejecutar_analisis,

            args=(urls,),

            daemon=True

        )

        hilo.start()


    # =================================================
    # 8. EXTRAER LAS TRES PAGINAS
    # =================================================

    def ejecutar_analisis(self, urls):

        textos = []

        errores = []

        for i, url in enumerate(urls):

            self.root.after(

                0,

                lambda n=i: self.estado.config(

                    text=f"Extrayendo contenido de la pagina {n + 1}..."

                )

            )

            try:

                texto = extraer_texto(url)

                palabras = procesar_texto(texto)

                if not palabras:

                    raise ValueError(
                        "No se encontro texto suficiente."
                    )

                textos.append(palabras)

            except Exception as e:

                textos.append(None)

                errores.append(

                    f"Pagina {i + 1}: {url}\nError: {e}"

                )

        # Enviar resultados a la interfaz.

        self.root.after(

            0,

            lambda: self.mostrar_resultados(
                urls,
                textos,
                errores
            )

        )


    # =================================================
    # 9. MOSTRAR RESULTADOS
    # =================================================

    def mostrar_resultados(
        self,
        urls,
        textos,
        errores
    ):

        self.resultados.delete(
            "1.0",
            tk.END
        )

        self.resultados.insert(

            tk.END,

            "========== PAGINAS ANALIZADAS ==========\n\n"

        )

        # Mostrar informacion de las paginas.

        for i, palabras in enumerate(textos):

            self.resultados.insert(

                tk.END,

                f"PAGINA {i + 1}\n"

            )

            self.resultados.insert(

                tk.END,

                f"URL: {urls[i]}\n"

            )

            if palabras is not None:

                self.resultados.insert(

                    tk.END,

                    f"Palabras procesadas: {len(palabras)}\n"

                )

                self.resultados.insert(

                    tk.END,

                    f"Palabras unicas: {len(set(palabras))}\n\n"

                )

            else:

                self.resultados.insert(

                    tk.END,

                    "No se pudo extraer el contenido.\n\n"

                )

        # -----------------------------------------
        # REALIZAR LAS TRES COMPARACIONES
        # -----------------------------------------

        self.resultados.insert(

            tk.END,

            "\n========== COMPARACIONES ==========\n\n"

        )

        pares = [

            (0, 1),

            (0, 2),

            (1, 2)

        ]

        comparaciones_validas = 0

        for a, b in pares:

            # Saltar paginas que no se pudieron extraer.

            if textos[a] is None or textos[b] is None:

                continue

            resultado = calcular_similitud(

                textos[a],

                textos[b]

            )

            comparaciones_validas += 1

            self.resultados.insert(

                tk.END,

                f"COMPARACION: PAGINA {a + 1} VS PAGINA {b + 1}\n"

            )

            self.resultados.insert(

                tk.END,

                f"Vocabulario unico: {len(resultado['vocabulario'])}\n"

            )

            self.resultados.insert(

                tk.END,

                f"Vector A: {resultado['vector1'].tolist()}\n"

            )

            self.resultados.insert(

                tk.END,

                f"Vector B: {resultado['vector2'].tolist()}\n"

            )

            self.resultados.insert(

                tk.END,

                f"Producto punto: {resultado['producto_punto']}\n"

            )

            self.resultados.insert(

                tk.END,

                f"Magnitud A: {resultado['magnitud1']:.2f}\n"

            )

            self.resultados.insert(

                tk.END,

                f"Magnitud B: {resultado['magnitud2']:.2f}\n"

            )

            self.resultados.insert(

                tk.END,

                f"PORCENTAJE DE SIMILITUD: {resultado['porcentaje']:.2f}%\n"

            )

            self.resultados.insert(

                tk.END,

                "-" * 65 + "\n\n"

            )

        # -----------------------------------------
        # MOSTRAR ERRORES SI EXISTEN
        # -----------------------------------------

        if errores:

            self.resultados.insert(

                tk.END,

                "\n========== ERRORES ==========\n\n"

            )

            for error in errores:

                self.resultados.insert(

                    tk.END,

                    error + "\n\n"

                )

        # -----------------------------------------
        # FINALIZAR
        # -----------------------------------------

        if comparaciones_validas == 0:

            self.estado.config(

                text="No se pudieron realizar comparaciones.",

                fg="red"

            )

        else:

            self.estado.config(

                text=f"Analisis terminado. Comparaciones realizadas: {comparaciones_validas}/3",

                fg="green"

            )

        self.boton.config(
            state="normal"
        )


# =====================================================
# 10. EJECUTAR APLICACION
# =====================================================

if __name__ == "__main__":

    root = tk.Tk()

    app = ComparadorWeb(root)

    root.mainloop()
