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

    for persona in personas:
        valores.append(persona[dato])

    minimo = min(valores)
    maximo = max(valores)

    for persona in personas:

        if maximo != minimo:
            persona[dato] = (persona[dato] - minimo) / (maximo - minimo)
        else:
            persona[dato] = 0

print("\n--- DATOS NORMALIZADOS ---")

for persona in personas:

    print(
        f"{persona['nombre']} | "
        f"Estatura: {persona['estatura']:.4f} | "
        f"Salario: {persona['salario']:.4f} | "
        f"Peso: {persona['peso']:.4f} | "
        f"Masculino: {persona['masculino']:.4f} | "
        f"Femenino: {persona['femenino']:.4f} | "
        f"Talla: {persona['talla_num']:.4f} | "
        f"Paga: {persona['paga']}"
    )

print("\n--- CREACIÓN DE GRUPOS ---")

cantidad_grupos = int(input("¿Cuántos grupos quieres hacer?: "))

if cantidad_grupos < 2 or cantidad_grupos > len(personas)-3:

    print("Error: debes elegir entre 2 y no mas de", len(personas)-3, "grupos.")

else:

    random.shuffle(personas)

    grupos = []

    for i in range(cantidad_grupos):
        grupos.append([])

    for i, persona in enumerate(personas):

        posicion_grupo = i % cantidad_grupos

        grupos[posicion_grupo].append(persona)

    for i, grupo in enumerate(grupos):

        nombre_grupo = chr(65 + i)

        print(f"\n--- GRUPO {nombre_grupo} ({len(grupo)} personas) ---")

        for persona in grupo:

            print(
                f"{persona['nombre']} | "
                f"Estatura: {persona['estatura']:.4f} | "
                f"Salario: {persona['salario']:.4f} | "
                f"Peso: {persona['peso']:.4f} | "
                f"Sexo: {persona['sexo']} | "
                f"Talla: {persona['talla']} | "
                f"Paga: {persona['paga']}"
            )