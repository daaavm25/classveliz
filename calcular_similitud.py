# Define una función principal para agrupar todo el proceso de comparación
def calcular_similitud():
    
    # Muestra un título decorativo en la consola
    print("\n--- COMPARACIÓN DE TEXTOS ---")
    
    # Pide la primera frase, la pasa a minúsculas y la separa en palabras usando espacios
    f1 = input("Frase 1: ").lower().split()
    
    # Pide la segunda frase, la pasa a minúsculas y la separa en palabras usando espacios
    f2 = input("Frase 2: ").lower().split()
    
    # Une ambas listas, elimina duplicados automáticamente con set y ordena el resultado alfabéticamente
    vocabulario = sorted(list(set(f1 + f2)))
    
    # Crea el vector binario A recorriendo el vocabulario: pone 1 si la palabra está en f1, o 0 si no
    v1 = [1 if p in f1 else 0 for p in vocabulario]
    
    # Crea el vector binario B recorriendo el vocabulario: pone 1 si la palabra está en f2, o 0 si no
    v2 = [1 if p in f2 else 0 for p in vocabulario]
    
    # Calcula el producto punto multiplicando los elementos emparejados de v1 y v2 y sumándolos todos
    producto_punto = sum(a * b for a, b in zip(v1, v2))
    
    # Eleva al cuadrado cada número del vector 1, los suma y saca la raíz cuadrada elevando a la 0.5
    mag1 = sum(a**2 for a in v1) ** 0.5
    
    # Eleva al cuadrado cada número del vector 2, los suma y saca la raíz cuadrada elevando a la 0.5
    mag2 = sum(b**2 for b in v2) ** 0.5
    
    # Aplica la fórmula de similitud: si alguna magnitud es 0 da 0%, de lo contrario divide el producto punto entre las magnitudes y multiplica por 100
    porcentaje = 0.0 if mag1 == 0 or mag2 == 0 else (producto_punto / (mag1 * mag2)) * 100
    
    # Imprime en pantalla la lista con el vocabulario único encontrado
    print(f"\nVocabulario único: {vocabulario}")
    
    # Imprime el vector binario generado para la primera frase
    print(f"Vector A (Frase 1): {v1}")
    
    # Imprime el vector binario generado para la segunda frase
    print(f"Vector B (Frase 2): {v2}")
    
    # Imprime el resultado total de la multiplicación y suma del producto punto
    print(f"Producto Punto (A • B): {producto_punto}")
    
    # Imprime la magnitud calculada del primer vector con dos decimales
    print(f"Magnitud ||A||: {mag1:.2f}")
    
    # Imprime la magnitud calculada del segundo vector con dos decimales
    print(f"Magnitud ||B||: {mag2:.2f}")
    
    # Imprime el porcentaje final de similitud redondeado a dos decimales
    print(f"Porcentaje de Similitud: {porcentaje:.2f}%\n")

# Comprueba si este archivo es el que se está ejecutando directamente
if __name__ == "__main__":
    
    # Llama y ejecuta la función principal para que el programa comience a funcionar
    calcular_similitud()