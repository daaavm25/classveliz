
import tkinter as tk
from tkinter import messagebox, scrolledtext
import threading, re, numpy as np
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from urllib.parse import urlparse

# 1. PALABRAS IGNORADAS
IGNORADAS = {"para", "como", "pero", "porque", "cuando", "donde", "desde", "hasta", "sobre", "entre", "tambien", "esto", "esta", "este", "tiene", "puede", "ser", "son", "fue", "han", "hay", "del", "las", "los", "una", "uno", "por", "con", "sin", "que", "mas", "muy", "sus", "nos", "les", "despues", "antes", "todo", "todos", "cada", "cual", "quien", "the", "and", "for", "with", "from", "this", "that", "you", "are", "your", "not", "can", "our", "all", "has", "was", "were", "will"}

# 2. VALIDAR ENLACES
def validar_url(url):
    datos = urlparse(url.strip())
    return datos.scheme in ("http", "https") and bool(datos.netloc)

# 3. EXTRAER TEXTO DE LAS PAGINAS
def extraer_texto(url):
    options = webdriver.ChromeOptions()
    options.add_argument("--headless=new")
    options.add_argument("--disable-gpu")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    driver = webdriver.Chrome(options=options)
    try:
        driver.get(url)
        WebDriverWait(driver, 20).until(EC.presence_of_element_located((By.TAG_NAME, "body")))
        soup = BeautifulSoup(driver.page_source, "html.parser")
        for elemento in soup(["script", "style", "nav", "footer", "header", "aside", "noscript", "svg", "form"]):
            elemento.decompose()
        contenido = soup.find("main") or soup.find("article") or soup.body
        return contenido.get_text(separator=" ", strip=True) if contenido else ""
    finally:
        driver.quit()

# 4. LIMPIAR Y PROCESAR TEXTO
def procesar_texto(texto):
    palabras = re.findall(r"[a-záéíóúüñ]+", texto.lower())
    return [p for p in palabras if len(p) > 2 and p not in IGNORADAS]

# 5. ALGORITMO DE SIMILITUD DEL COSENO
def calcular_similitud(palabras1, palabras2):
    vocabulario = sorted(set(palabras1 + palabras2))
    v1 = np.array([1 if p in palabras1 else 0 for p in vocabulario])
    v2 = np.array([1 if p in palabras2 else 0 for p in vocabulario])
    producto_punto = np.dot(v1, v2)
    mag1, mag2 = np.linalg.norm(v1), np.linalg.norm(v2)
    porcentaje = 0.0 if mag1 == 0 or mag2 == 0 else (producto_punto / (mag1 * mag2)) * 100
    return {"vocabulario": vocabulario, "v1": v1, "v2": v2, "producto": producto_punto, "mag1": mag1, "mag2": mag2, "porcentaje": porcentaje}

# 6. INTERFAZ GRAFICA
class ComparadorWeb:
    def __init__(self, root):
        self.root = root
        self.root.title("Comparador de Similitud Web")
        self.root.geometry("900x750")
        self.root.minsize(700, 600)

        tk.Label(root, text="COMPARADOR DE SIMILITUD WEB", font=("Arial", 18, "bold"), fg="#24292e").pack(pady=15)
        tk.Label(root, text="Ingresa tres enlaces para extraer y comparar su contenido.").pack(pady=5)

        self.entradas = []
        for i in range(3):
            marco = tk.Frame(root)
            marco.pack(fill="x", padx=25, pady=8)
            tk.Label(marco, text=f"Página {i+1}:", font=("Arial", 10, "bold"), width=12).pack(side="left")
            entrada = tk.Entry(marco, font=("Arial", 10))
            entrada.pack(side="left", fill="x", expand=True)
            self.entradas.append(entrada)

        self.boton = tk.Button(root, text="EXTRAER Y COMPARAR", command=self.iniciar, bg="#24292e", fg="white", font=("Arial", 11, "bold"), height=2)
        self.boton.pack(fill="x", padx=25, pady=15)

        self.estado = tk.Label(root, text="Esperando enlaces...", fg="blue")
        self.estado.pack(pady=5)

        tk.Label(root, text="RESULTADOS DEL ANALISIS", font=("Arial", 12, "bold")).pack(pady=5)
        self.resultados = scrolledtext.ScrolledText(root, width=100, height=25, font=("Consolas", 9), wrap="word")
        self.resultados.pack(fill="both", expand=True, padx=20, pady=10)

    # 7. INICIAR AUTOMATIZACION
    def iniciar(self):
        urls = [entrada.get().strip() for entrada in self.entradas]
        if not all(urls):
            messagebox.showerror("Error", "Debes ingresar los tres enlaces.")
            return
        if not all(validar_url(url) for url in urls):
            messagebox.showerror("Error", "Uno o mas enlaces no son validos. Usa http:// o https://.")
            return
        if len(set(urls)) != 3:
            messagebox.showerror("Error", "Debes ingresar tres enlaces diferentes.")
            return

        self.boton.config(state="disabled")
        self.resultados.delete("1.0", tk.END)
        self.estado.config(text="Iniciando automatizacion...", fg="blue")
        threading.Thread(target=self.ejecutar_analisis, args=(urls,), daemon=True).start()

    # 8. EXTRAER LAS TRES PAGINAS
    def ejecutar_analisis(self, urls):
        textos, errores = [], []
        for i, url in enumerate(urls):
            self.root.after(0, lambda n=i: self.estado.config(text=f"Extrayendo contenido de la pagina {n+1}..."))
            try:
                texto = extraer_texto(url)
                palabras = procesar_texto(texto)
                if not palabras:
                    raise ValueError("No se encontro texto suficiente.")
                textos.append(palabras)
            except Exception as e:
                textos.append(None)
                errores.append(f"Pagina {i+1}: {url}\nError: {e}")

        self.root.after(0, lambda: self.mostrar_resultados(urls, textos, errores))

    # 9. MOSTRAR RESULTADOS
    def mostrar_resultados(self, urls, textos, errores):
        self.resultados.delete("1.0", tk.END)
        self.resultados.insert(tk.END, "========== PAGINAS ANALIZADAS ==========\n\n")

        for i, palabras in enumerate(textos):
            self.resultados.insert(tk.END, f"PAGINA {i+1}\nURL: {urls[i]}\n")
            if palabras is not None:
                self.resultados.insert(tk.END, f"Palabras procesadas: {len(palabras)}\nPalabras unicas: {len(set(palabras))}\n\n")
            else:
                self.resultados.insert(tk.END, "No se pudo extraer el contenido.\n\n")

        self.resultados.insert(tk.END, "\n========== COMPARACIONES ==========\n\n")
        pares = [(0, 1), (0, 2), (1, 2)]
        comparaciones = 0

        for a, b in pares:
            if textos[a] is None or textos[b] is None:
                continue

            r = calcular_similitud(textos[a], textos[b])
            comparaciones += 1

            self.resultados.insert(tk.END, f"COMPARACION: PAGINA {a+1} VS PAGINA {b+1}\n")
            self.resultados.insert(tk.END, f"Vocabulario unico: {len(r['vocabulario'])}\n")
            self.resultados.insert(tk.END, f"Vector A: {r['v1'].tolist()}\n")
            self.resultados.insert(tk.END, f"Vector B: {r['v2'].tolist()}\n")
            self.resultados.insert(tk.END, f"Producto punto: {r['producto']}\n")
            self.resultados.insert(tk.END, f"Magnitud A: {r['mag1']:.2f}\n")
            self.resultados.insert(tk.END, f"Magnitud B: {r['mag2']:.2f}\n")
            self.resultados.insert(tk.END, f"PORCENTAJE DE SIMILITUD: {r['porcentaje']:.2f}%\n")
            self.resultados.insert(tk.END, "-" * 60 + "\n\n")

        if errores:
            self.resultados.insert(tk.END, "\n========== ERRORES ==========\n\n")
            for error in errores:
                self.resultados.insert(tk.END, error + "\n\n")

        if comparaciones == 0:
            self.estado.config(text="No se pudieron realizar comparaciones.", fg="red")
        else:
            self.estado.config(text=f"Analisis terminado. Comparaciones: {comparaciones}/3", fg="green")

        self.boton.config(state="normal")


# 10. EJECUTAR PROGRAMA
if __name__ == "__main__":
    root = tk.Tk()
    app = ComparadorWeb(root)
    root.mainloop()
