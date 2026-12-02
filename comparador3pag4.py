
import re, time, numpy as np
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from urllib.parse import urlparse


IGNORADAS = set("para como pero porque cuando donde desde hasta sobre entre tambien esto esta este tiene puede ser son fue han hay del las los una uno por con sin que mas muy sus nos les despues antes todo todos cada cual quien the and for with from this that you are your not can our all has was were will".split())


def validar_url(url):
    u = urlparse(url.strip())
    return u.scheme in ("http", "https") and bool(u.netloc)

# EXTRAER TEXTO Y RECORRER LA PÁGINA
def extraer_texto(driver, url, numero):
    print(f"\n[+] Abriendo página {numero}: {url}")
    driver.get(url)
    WebDriverWait(driver, 25).until(EC.presence_of_element_located((By.TAG_NAME, "body")))
    time.sleep(2)
    print("[+] Recorriendo página...")
    altura, posicion = 0, 0
    while posicion < altura or posicion == 0:
        posicion += 450
        driver.execute_script("window.scrollTo({top: arguments[0], behavior: 'smooth'});", posicion)
        time.sleep(0.5)
        nueva_altura = driver.execute_script("return document.body.scrollHeight")
        if nueva_altura == altura and posicion >= altura:
            break
        altura = nueva_altura
    driver.execute_script("window.scrollTo({top: 0, behavior: 'smooth'});")
    time.sleep(1.5)
    print("[+] Extrayendo texto...")
    soup = BeautifulSoup(driver.page_source, "html.parser")
    for e in soup(["script", "style", "nav", "footer", "header", "aside", "noscript", "svg", "form"]):
        e.decompose()
    contenido = soup.find("main") or soup.find("article") or soup.body
    return contenido.get_text(" ", strip=True) if contenido else ""


def procesar_texto(texto):
    return [p for p in re.findall(r"[a-záéíóúüñ]+", texto.lower()) if len(p) > 2 and p not in IGNORADAS]


def calcular_similitud(p1, p2):
    vocabulario = sorted(set(p1 + p2))
    s1, s2 = set(p1), set(p2)
    v1 = np.array([int(p in s1) for p in vocabulario])
    v2 = np.array([int(p in s2) for p in vocabulario])
    producto = np.dot(v1, v2)
    m1, m2 = np.linalg.norm(v1), np.linalg.norm(v2)
    porcentaje = producto / (m1 * m2) * 100 if m1 and m2 else 0
    return vocabulario, v1, v2, producto, m1, m2, porcentaje


def solicitar_enlaces():
    urls = []
    print("\n========== COMPARADOR DE SIMILITUD WEB ==========")
    for i in range(3):
        while True:
            url = input(f"\nIngresa el enlace de la página {i+1}: ").strip()
            if not validar_url(url):
                print("Error: ingresa un enlace válido con http:// o https://.")
            elif url in urls:
                print("Error: los enlaces deben ser diferentes.")
            else:
                urls.append(url)
                break
    return urls


def ejecutar_automatizacion(urls):
    textos = [None] * 3
    try:
        opciones = webdriver.ChromeOptions()
        opciones.add_argument("--start-maximized")
        opciones.add_argument("--disable-dev-shm-usage")
        driver = webdriver.Chrome(options=opciones)
        driver.set_page_load_timeout(40)
        for i, url in enumerate(urls):
            try:
                palabras = procesar_texto(extraer_texto(driver, url, i+1))
                if not palabras:
                    raise ValueError("No se encontró texto suficiente.")
                textos[i] = palabras
                print(f"[OK] Página {i+1}: {len(palabras)} palabras procesadas.")
            except Exception as e:
                print(f"[ERROR] Página {i+1}: {e}")
        driver.quit()
    except Exception as e:
        print(f"\n[ERROR] No se pudo iniciar Chrome: {e}")
    return textos


def mostrar_resultados(urls, textos):
    print("\n========== PÁGINAS ANALIZADAS ==========")
    for i, palabras in enumerate(textos):
        print(f"\nPÁGINA {i+1}: {urls[i]}")
        print(f"Palabras procesadas: {len(palabras)}" if palabras else "No se pudo extraer contenido.")
        if palabras:
            print(f"Palabras únicas: {len(set(palabras))}")
    print("\n========== COMPARACIONES DE SIMILITUD ==========")
    comparaciones = 0
    for a, b in [(0, 1), (0, 2), (1, 2)]:
        if textos[a] is None or textos[b] is None:
            print(f"\nNo se puede comparar página {a+1} con página {b+1}.")
            continue
        vocab, v1, v2, producto, m1, m2, porcentaje = calcular_similitud(textos[a], textos[b])
        comparaciones += 1
        print(f"\nPÁGINA {a+1} VS PÁGINA {b+1}")
        print(f"Vocabulario: {len(vocab)} palabras")
        print(f"Vector A: {v1.tolist()}")
        print(f"Vector B: {v2.tolist()}")
        print(f"Producto punto: {producto}")
        print(f"Magnitud A: {m1:.2f} | Magnitud B: {m2:.2f}")
        print(f"SIMILITUD: {porcentaje:.2f}%")
        print("-" * 55)
    print(f"\nAnálisis terminado. Comparaciones realizadas: {comparaciones}/3")


if __name__ == "__main__":
    enlaces = solicitar_enlaces()
    textos = ejecutar_automatizacion(enlaces)
    mostrar_resultados(enlaces, textos)
