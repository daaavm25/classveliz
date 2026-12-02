
import tkinter as tk
from tkinter import messagebox, scrolledtext
import threading, re, time, numpy as np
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

# 3. RECORRER Y EXTRAER TEXTO DE UNA PAGINA
def extraer_texto(driver, url, numero):
    driver.get(url)
    WebDriverWait(driver, 25).until(
        EC.presence_of_element_located((By.TAG_NAME, "body"))
    )
    time.sleep(2)

    # Bajar progresivamente por toda la pagina
    altura = driver.execute_script("return document.body.scrollHeight")
    posicion = 0
    pasos = 0

    while posicion < altura and pasos < 80:
        posicion += 450
        driver.execute_script(
            "window.scrollTo({top: arguments[0], behavior: 'smooth'});",
            posicion
        )
        time.sleep(0.5)
        altura = driver.execute_script("return document.body.scrollHeight")
        pasos += 1

    # Esperar al final y regresar hacia arriba
    time.sleep(1)
    driver.execute_script("window.scrollTo({top: 0, behavior: 'smooth'});")
    time.sleep(1.5)

    # Obtener el HTML después del recorrido
    soup = BeautifulSoup(driver.page_source, "html.parser")

    for elemento in soup(["script", "style", "nav", "footer", "header", "aside", "noscript", "svg", "form"]):
        elemento.decompose()

    contenido = soup.find("main") or soup.find("article") or soup.body
    return contenido.get_text(separator=" ", strip=True) if contenido else ""

# 4. LIMPIAR Y PROCESAR TEXTO
def procesar_texto(texto):
    palabras = re.findall(r"[a-záéíóúüñ]+", texto.lower())
    return [p for p in palabras if len(p) > 2 and p not in IGNORADAS]

# 5. ALGORITMO DE SIMILITUD DEL COSENO
def calcular_similitud(palabras1, palabras2):
    vocabulario = sorted(set(palabras1 + palabras2))
    v1 = np.array([1 if p in palabras1 else 0 for p in vocabulario])
    v2 = np.array([1 if p in palabras2 else 0 for p in vocabulario])
    producto = np.dot(v1, v2)
    mag1, mag2 = np.linalg.norm(v1), np.linalg.norm(v2)
    porcentaje = 0 if mag1 == 0 or mag2 == 0 else (producto / (mag1 * mag2)) * 100
    return {
        "vocabulario": vocabulario,
        "v1": v1,
        "v2": v2,
        "producto": producto,
        "mag1": mag1,
        "mag2": mag2,
        "porcentaje": porcentaje
    }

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

        self.boton = tk.Button(root, text="INICIAR AUTOMATIZACION Y COMPARAR", command=self.iniciar, bg="#24292e", fg="white", font=("Arial", 11, "bold"), height=2)
        self.boton.pack(fill="x", padx=25, pady=15)

        self.estado = tk.Label(root, text="Esperando enlaces...", fg="blue", font=("Arial", 10))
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
            messagebox.showerror("Error", "Uno o más enlaces no son válidos. Usa http:// o https://.")
            return

        if len(set(urls)) != 3:
            messagebox.showerror("Error", "Debes ingresar tres enlaces diferentes.")
            return

        self.boton.config(state="disabled")
        self.resultados.delete("1.0", tk.END)
        self.estado.config(text="Abriendo Google Chrome...", fg="blue")

        threading.Thread(target=self.ejecutar_analisis, args=(urls,), daemon=True).start()

    # 8. AUTOMATIZAR LAS TRES PAGINAS
    def ejecutar_analisis(self, urls):
        textos, errores = [], []
        driver = None

        try:
            # Chrome se abre de forma visible
            options = webdriver.ChromeOptions()
            options.add_argument("--start-maximized")
            options.add_argument("--disable-blink-features=AutomationControlled")
            options.add_argument("--disable-dev-shm-usage")

            driver = webdriver.Chrome(options=options)
            driver.set_page_load_timeout(40)

            for i, url in enumerate(urls):
                numero = i + 1

                self.root.after(0, lambda n=numero: self.estado.config(
                    text=f"Visitando página {n}: recorriendo y extrayendo texto..."
                ))

                try:
                    texto = extraer_texto(driver, url, numero)
                    palabras = procesar_texto(texto)

                    if not palabras:
                        raise ValueError("No se encontró texto suficiente.")

                    textos.append(palabras)

                except Exception as e:
                    textos.append(None)
                    errores.append(f"Página {numero}: {url}\nError: {e}")

            self.root.after(0, lambda: self.estado.config(
                text="Automatización terminada. Calculando similitud..."
            ))

        except Exception as e:
            error = str(e)
            self.root.after(0, lambda error=error: self.finalizar_error(error))
            return

        finally:
            if driver is not None:
                driver.quit()

        self.root.after(0, lambda: self.mostrar_resultados(urls, textos, errores))

    # 9. MOSTRAR RESULTADOS
    def mostrar_resultados(self, urls, textos, errores):
        self.resultados.delete("1.0", tk.END)
        self.resultados.insert(tk.END, "========== PAGINAS ANALIZADAS ==========\n\n")

        for i, palabras in enumerate(textos):
            self.resultados.insert(tk.END, f"PAGINA {i+1}\nURL: {urls[i]}\n")
            if palabras is not None:
                self.resultados.insert(tk.END, f"Palabras procesadas: {len(palabras)}\n")
                self.resultados.insert(tk.END, f"Palabras unicas: {len(set(palabras))}\n\n")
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
            self.estado.config(text=f"Análisis terminado. Comparaciones realizadas: {comparaciones}/3", fg="green")

        self.boton.config(state="normal")

    # 10. MOSTRAR ERROR GENERAL
    def finalizar_error(self, error):
        self.estado.config(text="Ocurrió un error en la automatización.", fg="red")
        self.resultados.insert(tk.END, f"\nERROR: {error}")
        self.boton.config(state="normal")


# 11. EJECUTAR PROGRAMA
if __name__ == "__main__":
    root = tk.Tk()
    app = ComparadorWeb(root)
    root.mainloop()
