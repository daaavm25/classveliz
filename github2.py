import tkinter as tk
import re, numpy as np, os, time
from pathlib import Path
from collections import Counter
from bs4 import BeautifulSoup
from wordcloud import WordCloud, ImageColorGenerator
from PIL import Image, ImageTk, ImageFilter
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

RUTA_IMAGEN = Path(__file__).with_name("imagen.png")
USER, PASS = os.getenv("GITHUB_USER", "l231080080@iztapalapa.tecnm.mx"), os.getenv("GITHUB_PASS", "ISC23800")
IGNORADAS = {"para", "como", "pero", "porque", "cuando", "donde", "desde", "hasta", "sobre", "entre", "tambien", "esto", "esta", "este", "tiene", "puede", "ser", "son", "fue", "han", "hay", "del", "las", "los", "una", "uno", "por", "con", "sin", "que", "mas", "muy", "sus", "nos", "les", "despues", "antes", "the", "and", "for", "with", "from", "this", "that", "you", "are", "your", "not", "can", "our", "all", "has", "git", "github", "commit", "branch", "main", "master", "file", "files", "code", "repository", "readme", "license", "use", "using", "sistema", "control", "asistencias", "project"}

def extraer_texto():
    options = webdriver.ChromeOptions()
    options.add_argument("--disable-blink-features=AutomationControlled")
    driver = webdriver.Chrome(options=options)
    texto = ""
    try:
        driver.get("https://github.com/login")
        WebDriverWait(driver, 15).until(EC.presence_of_element_located((By.ID, "login_field"))).send_keys(USER)
        driver.find_element(By.ID, "password").send_keys(PASS)
        driver.find_element(By.NAME, "commit").click()
        time.sleep(3)
        
        driver.get("https://github.com/ZaidTec/sistema-control-asistencias")
        readme = WebDriverWait(driver, 20).until(EC.presence_of_element_located((By.CSS_SELECTOR, "article.markdown-body")))
        
        
        driver.execute_script("arguments[0].style.border = '5px solid #ff5722'; arguments[0].style.backgroundColor = '#fff3e0';", readme)
        for i in range(1, 5):
            driver.execute_script(f"window.scrollBy(0, {i * 150});")
            time.sleep(0.5)
            
        soup = BeautifulSoup(driver.page_source, "html.parser")
        for el in soup(["script", "style", "nav", "footer", "header", "aside"]): el.decompose()
        texto = soup.get_text(separator=" ")
    except Exception as e:
        print(f"Error: {e}")
    finally:
        driver.quit()
    return texto

class App:
    def __init__(self, root):
        self.root = root
        self.root.title("Nube GitHub - ZaidTec")
        self.root.geometry("1000x900")
        
        self.img_pil = Image.open(RUTA_IMAGEN).convert("RGB")
        self.img_tk = ImageTk.PhotoImage(self.img_pil)
        
        tk.Button(root, text="Automatizar y Generar Nube", command=self.ejecutar, bg="#24292e", fg="white", font=("Arial", 11, "bold")).pack(fill="x", padx=10, pady=10)
        self.canvas = tk.Canvas(root, width=self.img_pil.width, height=self.img_pil.height, bg="white")
        self.canvas.pack(pady=10)
        self.canvas.create_image(0, 0, image=self.img_tk, anchor="nw")

    def ejecutar(self):
        raw = extraer_texto()
        if not raw.strip(): return
        
        palabras = [p for p in re.findall(r"[a-záéíóúüña-zA-Z]+", raw.lower()) if len(p) > 3 and p not in IGNORADAS]
        frecuencias = dict(Counter(palabras).most_common(350))
        
        mask = np.where(np.array(self.img_pil.convert("L").filter(ImageFilter.MaxFilter(7))) > 210, 255, 0).astype(np.uint8)
        
        wc = WordCloud(background_color="white", mask=mask, max_words=350, max_font_size=45, min_font_size=4, collocations=False, color_func=ImageColorGenerator(np.array(self.img_pil)), random_state=42, margin=1)
        wc.generate_from_frequencies(frecuencias)
        
        res_arr = np.array(wc.to_image().convert("RGB"))
        res_arr[np.all(np.array(self.img_pil) > 220, axis=-1)] = [255, 255, 255]
        
        self.img_res = ImageTk.PhotoImage(Image.fromarray(res_arr))
        self.canvas.delete("all")
        self.canvas.create_image(0, 0, image=self.img_res, anchor="nw")

if __name__ == "__main__":
    root = tk.Tk()
    App(root)
    root.mainloop()