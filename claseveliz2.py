import math

personas = [
    {"nombre": "Persona 1", "estatura": 170, "salario": 5000, "peso": 65, "sexo": "m", "talla": "c", "paga": "si"},
    {"nombre": "Persona 2", "estatura": 179, "salario": 8000, "peso": 55, "sexo": "m", "talla": "g", "paga": "no"},
    {"nombre": "Persona 3", "estatura": 156, "salario": 7000, "peso": 49, "sexo": "m", "talla": "m", "paga": "si"},
    {"nombre": "Persona 4", "estatura": 165, "salario": 6000, "peso": 70, "sexo": "f", "talla": "m", "paga": "si"},
    {"nombre": "Persona 5", "estatura": 180, "salario": 4000, "peso": 80, "sexo": "f", "talla": "c", "paga": "no"},
    {"nombre": "Persona 6", "estatura": 175, "salario": 9000, "peso": 85, "sexo": "f", "talla": "g", "paga": "no"}
]

for persona in personas:

    if persona["sexo"] == "m":
        persona["masculino"] = 1
        persona["femenino"] = 0
    else:
        persona["masculino"] = 0
        persona["femenino"] = 1

    if persona["talla"] == "c":
        persona["talla_num"] = 1
    elif persona["talla"] == "m":
        persona["talla_num"] = 2
    elif persona["talla"] == "g":
        persona["talla_num"] = 3

print("--- DATOS DE LA NUEVA PERSONA ---")
nombre = input("Ingresa nombre: ")
estatura = int(input("Ingresa estatura en cm: "))
salario = float(input("Ingresa salario: "))
peso = float(input("Ingresa peso en kg: "))
sexo = input("Ingresa sexo (m/f): ").lower()
talla = input("Ingresa talla (c/m/g): ").lower()

if sexo == "m":
    masc_nuevo = 1
    fem_nuevo = 0
else:
    masc_nuevo = 0
    fem_nuevo = 1

if talla == "c":
    talla_num_nueva = 1
elif talla == "m":
    talla_num_nueva = 2
elif talla == "g":
    talla_num_nueva = 3

nueva_persona = {
    "nombre": nombre,
    "estatura": estatura,
    "salario": salario,
    "peso": peso,
    "masculino": masc_nuevo,
    "femenino": fem_nuevo,
    "talla_num": talla_num_nueva
}
todos = personas + [nueva_persona]

datos_normalizar = ["estatura", "salario", "peso", "masculino", "femenino", "talla_num"]

for dato in datos_normalizar:
    valores = []
    for persona in todos:
        valores.append(persona[dato])

    minimo = min(valores)
    maximo = max(valores)

    for persona in todos:
        if maximo != minimo:
            persona[dato] = (persona[dato] - minimo) / (maximo - minimo)
        else:
            persona[dato] = 0

for persona in personas:
    distancia = math.sqrt(
        (persona["estatura"] - nueva_persona["estatura"]) ** 2 +
        (persona["salario"] - nueva_persona["salario"]) ** 2 +
        (persona["peso"] - nueva_persona["peso"]) ** 2 +
        (persona["masculino"] - nueva_persona["masculino"]) ** 2 +
        (persona["femenino"] - nueva_persona["femenino"]) ** 2 +
        (persona["talla_num"] - nueva_persona["talla_num"]) ** 2
    )
    persona["distancia"] = round(distancia, 5)

print("\n--- DISTANCIAS CALCULADAS ---")
for persona in personas:
    print(f"{persona['nombre']}: {persona['distancia']} (Paga: {persona['paga']})")

personas.sort(key=lambda persona: persona["distancia"])

print("\n--- DISTANCIAS ORDENADAS ---")
for persona in personas:
    print(f"{persona['nombre']}: {persona['distancia']} (Paga: {persona['paga']})")

cantidad = len(personas)
if cantidad % 2 == 0:
    k = cantidad - 1
else:
    k = cantidad

personas_cercanas = personas[:k]

print(f"\n--- LAS {k} PERSONAS MÁS CERCANAS (Vecinos) ---")
for persona in personas_cercanas:
    print(f"{persona['nombre']} -> Distancia: {persona['distancia']} | Paga: {persona['paga']}")