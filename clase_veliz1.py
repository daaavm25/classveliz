import math
import random

personas = []

for i in range(1, 106):

    estatura = random.randint(150, 190)
    salario = random.randint(4000, 10000)
    peso = random.randint(45, 95)

    sexo = random.choice(["m", "f"])
    talla = random.choice(["c", "m", "g"])

    paga = random.choice(["si", "no"])

    persona = {
        "nombre": f"Persona {i}",
        "estatura": estatura,
        "salario": salario,
        "peso": peso,
        "sexo": sexo,
        "talla": talla,
        "paga": paga
    }

    personas.append(persona)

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
print("(ejemplo:Beto, 178, 6500, 68, m, m)")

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

datos_normalizar = [
    "estatura",
    "salario",
    "peso",
    "masculino",
    "femenino",
    "talla_num"
]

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

print("DATOS NORMALIZADOS")

for persona in todos:

    print(
        f"{persona['nombre']} | "
        f"Estatura: {persona['estatura']:.4f} | "
        f"Salario: {persona['salario']:.4f} | "
        f"Peso: {persona['peso']:.4f} | "
        f"Masculino: {persona['masculino']:.4f} | "
        f"Femenino: {persona['femenino']:.4f} | "
        f"Talla: {persona['talla_num']:.4f}"
    )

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

print("DISTANCIAS CALCULADAS")

for persona in personas:

    print(
        f"{persona['nombre']}: "
        f"{persona['distancia']} "
        f"(Paga: {persona['paga']})"
    )

personas.sort(key=lambda persona: persona["distancia"])

print("DISTANCIAS ORDENADAS")

for persona in personas:

    print(
        f"{persona['nombre']}: "
        f"{persona['distancia']} "
        f"(Paga: {persona['paga']})"
    )

cantidad = len(personas)

k = random.choice(range(1, cantidad + 1, 2))
print('xxxxxxxxxxxxxxxxxx',  k, 'xxxxxxxxxxx')
personas_cercanas = personas[:k]

print(f"\n--- LAS {k} PERSONAS MÁS CERCANAS ---")

for persona in personas_cercanas:

    print(
        f"{persona['nombre']} -> "
        f"Distancia: {persona['distancia']} | "
        f"Paga: {persona['paga']}"
    )

pagan = 0
no_pagan = 0

for persona in personas_cercanas:

    if persona["paga"] == "si":
        pagan += 1
    else:
        no_pagan += 1


probabilidad_paga = (pagan / k) * 100
probabilidad_no_paga = (no_pagan / k) * 100

print("PROBABILIDAD")

print(f"Personas que pagan: {pagan}")
print(f"Personas que no pagan: {no_pagan}")

print(
    f"Probabilidad de que pague: "
    f"{probabilidad_paga:.2f}%"
)

print(
    f"Probabilidad de que no pague: "
    f"{probabilidad_no_paga:.2f}%"
)


if probabilidad_paga > probabilidad_no_paga:
    print("\nPredicción: PROBABLEMENTE PAGARÁ")
else:
    print("\nPredicción: PROBABLEMENTE NO PAGARÁ")