def leer_texto(mensaje):
    while True:
        texto = input(mensaje).strip()

        if texto and texto.replace(" ", "").isalpha():
            return texto.lower().split()

        print("Error: ingresa únicamente letras y espacios.")


def calcular_similitud():
    
    print("\n--- COMPARACIÓN DE TEXTOS ---")
    
    f1 = leer_texto("Frase 1: ")
    
    f2 = leer_texto("Frase 2: ")
   
    vocabulario = sorted(list(set(f1 + f2)))
    
    v1 = [1 if p in f1 else 0 for p in vocabulario]
    v2 = [1 if p in f2 else 0 for p in vocabulario]
    
    producto_punto = sum(a * b for a, b in zip(v1, v2))
    
    mag1 = sum(a**2 for a in v1) ** 0.5    
    mag2 = sum(b**2 for b in v2) ** 0.5
    
    porcentaje = 0.0 if mag1 == 0 or mag2 == 0 else (producto_punto / (mag1 * mag2)) * 100
    
    print(f"\nVocabulario único: {vocabulario}")    
    print(f"Vector A (Frase 1): {v1}")
    print(f"Vector B (Frase 2): {v2}")
    print(f"Producto Punto (A • B): {producto_punto}")    
    print(f"Magnitud ||A||: {mag1:.2f}")
    print(f"Magnitud ||B||: {mag2:.2f}")
    
    print(f"Porcentaje de Similitud: {porcentaje:.2f}%\n")

if __name__ == "__main__":
    
    calcular_similitud()