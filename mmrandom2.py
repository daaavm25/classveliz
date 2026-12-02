

import random
import math

# ============================================================
# 1. GENERAR 105 PERSONAS
# ============================================================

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


# ============================================================
# 2. MOSTRAR LOS DATOS GENERADOS
# ============================================================

print("\n================ DATOS GENERADOS ================\n")

for persona in personas:
    print(
        persona["nombre"],
        "| Estatura:", persona["estatura"],
        "| Salario:", persona["salario"],
        "| Peso:", persona["peso"],
        "| Sexo:", persona["sexo"],
        "| Talla:", persona["talla"],
        "| Paga:", persona["paga"]
    )


# ============================================================
# 3. CONVERTIR LOS DATOS CATEGÓRICOS A NÚMEROS
# ============================================================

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
    else:
        persona["talla_num"] = 3


# ============================================================
# 4. NORMALIZACIÓN MIN-MAX
# ============================================================

campos = [
    "estatura",
    "salario",
    "peso",
    "masculino",
    "femenino",
    "talla_num"
]

for campo in campos:

    minimo = min(persona[campo] for persona in personas)
    maximo = max(persona[campo] for persona in personas)

    for persona in personas:

        if maximo == minimo:
            persona[campo + "_norm"] = 0
        else:
            persona[campo + "_norm"] = (
                (persona[campo] - minimo) /
                (maximo - minimo)
            )


# ============================================================
# 5. PEDIR CANTIDAD DE GRUPOS
# ============================================================

cantidad_grupos = int(input("\n¿Cuántos grupos quieres hacer? "))

while cantidad_grupos <= 0 or cantidad_grupos > len(personas):
    print("La cantidad de grupos debe estar entre 1 y", len(personas))
    cantidad_grupos = int(input("¿Cuántos grupos quieres hacer? "))


# ============================================================
# 6. ELEGIR LOS CENTROIDES INICIALES
# ============================================================

personas_aleatorias = random.sample(personas, cantidad_grupos)

centroides = []

for i, persona in enumerate(personas_aleatorias):

    centroide = {
        "grupo": i + 1,

        # Guardamos el nombre de la persona
        # que fue elegida como centroide inicial
        "origen": persona["nombre"],

        "estatura": persona["estatura_norm"],
        "salario": persona["salario_norm"],
        "peso": persona["peso_norm"],
        "masculino": persona["masculino_norm"],
        "femenino": persona["femenino_norm"],
        "talla_num": persona["talla_num_norm"]
    }

    centroides.append(centroide)


# ============================================================
# 7. MOSTRAR CENTROIDES INICIALES
# ============================================================

print("\n================ CENTROIDES INICIALES ================\n")

for centroide in centroides:

    print(
        f"Grupo {centroide['grupo']} | "
        f"Origen: {centroide['origen']} | "
        f"Estatura: {centroide['estatura']:.4f} | "
        f"Salario: {centroide['salario']:.4f} | "
        f"Peso: {centroide['peso']:.4f} | "
        f"Masculino: {centroide['masculino']:.4f} | "
        f"Femenino: {centroide['femenino']:.4f} | "
        f"Talla: {centroide['talla_num']:.4f}"
    )


# ============================================================
# 8. K-MEANS ITERATIVO
# ============================================================

MAX_ITERACIONES = 10
TOLERANCIA = 0.0001

for iteracion in range(1, MAX_ITERACIONES + 1):

    print("\n")
    print("======================================================")
    print("ITERACIÓN", iteracion)
    print("======================================================")


    # --------------------------------------------------------
    # 8.1 ASIGNAR CADA PERSONA AL CENTROIDE MÁS CERCANO
    # --------------------------------------------------------

    for persona in personas:

        mejor_grupo = None
        menor_distancia = float("inf")

        for centroide in centroides:

            distancia = math.sqrt(
                (persona["estatura_norm"] - centroide["estatura"]) ** 2 +
                (persona["salario_norm"] - centroide["salario"]) ** 2 +
                (persona["peso_norm"] - centroide["peso"]) ** 2 +
                (persona["masculino_norm"] - centroide["masculino"]) ** 2 +
                (persona["femenino_norm"] - centroide["femenino"]) ** 2 +
                (persona["talla_num_norm"] - centroide["talla_num"]) ** 2
            )

            if distancia < menor_distancia:

                menor_distancia = distancia
                mejor_grupo = centroide["grupo"]

        persona["grupo"] = mejor_grupo


    # --------------------------------------------------------
    # 8.2 MOSTRAR CUÁNTAS PERSONAS QUEDARON EN CADA GRUPO
    # --------------------------------------------------------

    print("\nPersonas por grupo:")

    for grupo in range(1, cantidad_grupos + 1):

        cantidad = 0

        for persona in personas:

            if persona["grupo"] == grupo:
                cantidad += 1

        print("Grupo", grupo, ":", cantidad, "personas")


    # --------------------------------------------------------
    # 8.3 GUARDAR LOS CENTROIDES ANTERIORES
    # --------------------------------------------------------

    centroides_anteriores = []

    for centroide in centroides:

        copia = {
            "grupo": centroide["grupo"],
            "origen": centroide["origen"],
            "estatura": centroide["estatura"],
            "salario": centroide["salario"],
            "peso": centroide["peso"],
            "masculino": centroide["masculino"],
            "femenino": centroide["femenino"],
            "talla_num": centroide["talla_num"]
        }

        centroides_anteriores.append(copia)


    # --------------------------------------------------------
    # 8.4 CALCULAR NUEVOS CENTROIDES
    # --------------------------------------------------------

    nuevos_centroides = []

    for grupo in range(1, cantidad_grupos + 1):

        personas_grupo = []

        for persona in personas:

            if persona["grupo"] == grupo:
                personas_grupo.append(persona)


        # ----------------------------------------------------
        # Si el grupo está vacío, conservamos su centroide
        # ----------------------------------------------------

        if len(personas_grupo) == 0:

            for centroide in centroides:

                if centroide["grupo"] == grupo:

                    nuevo = {
                        "grupo": grupo,
                        "origen": centroide["origen"],
                        "estatura": centroide["estatura"],
                        "salario": centroide["salario"],
                        "peso": centroide["peso"],
                        "masculino": centroide["masculino"],
                        "femenino": centroide["femenino"],
                        "talla_num": centroide["talla_num"]
                    }

                    nuevos_centroides.append(nuevo)

        else:

            cantidad = len(personas_grupo)

            nuevo = {
                "grupo": grupo,

                # El promedio ya no representa a una persona
                # específica, por eso indicamos que es promedio.
                "origen": f"Promedio Grupo {grupo}",

                "estatura": sum(
                    persona["estatura_norm"]
                    for persona in personas_grupo
                ) / cantidad,

                "salario": sum(
                    persona["salario_norm"]
                    for persona in personas_grupo
                ) / cantidad,

                "peso": sum(
                    persona["peso_norm"]
                    for persona in personas_grupo
                ) / cantidad,

                "masculino": sum(
                    persona["masculino_norm"]
                    for persona in personas_grupo
                ) / cantidad,

                "femenino": sum(
                    persona["femenino_norm"]
                    for persona in personas_grupo
                ) / cantidad,

                "talla_num": sum(
                    persona["talla_num_norm"]
                    for persona in personas_grupo
                ) / cantidad
            }

            nuevos_centroides.append(nuevo)


    # --------------------------------------------------------
    # 8.5 MOSTRAR LOS NUEVOS CENTROIDES
    # --------------------------------------------------------

    print("\nNuevos centroides:")

    for centroide in nuevos_centroides:

        print(
            f"Grupo {centroide['grupo']} | "
            f"{centroide['origen']} | "
            f"Estatura: {centroide['estatura']:.4f} | "
            f"Salario: {centroide['salario']:.4f} | "
            f"Peso: {centroide['peso']:.4f} | "
            f"Masculino: {centroide['masculino']:.4f} | "
            f"Femenino: {centroide['femenino']:.4f} | "
            f"Talla: {centroide['talla_num']:.4f}"
        )


    # --------------------------------------------------------
    # 8.6 COMPARAR CENTROIDES ANTERIORES Y NUEVOS
    # --------------------------------------------------------

    cambio_maximo = 0

    for anterior, nuevo in zip(
        centroides_anteriores,
        nuevos_centroides
    ):

        cambio_estatura = abs(
            anterior["estatura"] - nuevo["estatura"]
        )

        cambio_salario = abs(
            anterior["salario"] - nuevo["salario"]
        )

        cambio_peso = abs(
            anterior["peso"] - nuevo["peso"]
        )

        cambio_masculino = abs(
            anterior["masculino"] - nuevo["masculino"]
        )

        cambio_femenino = abs(
            anterior["femenino"] - nuevo["femenino"]
        )

        cambio_talla = abs(
            anterior["talla_num"] - nuevo["talla_num"]
        )


        cambio_grupo = max(
            cambio_estatura,
            cambio_salario,
            cambio_peso,
            cambio_masculino,
            cambio_femenino,
            cambio_talla
        )


        if cambio_grupo > cambio_maximo:
            cambio_maximo = cambio_grupo


    print("\nCambio máximo:", round(cambio_maximo, 6))


    # --------------------------------------------------------
    # 8.7 VERIFICAR SI YA CONVERGIÓ
    # --------------------------------------------------------

    if cambio_maximo < TOLERANCIA:

        print("\nLos centroides ya no cambian.")
        print("K-Means terminó en la iteración", iteracion)

        centroides = nuevos_centroides

        break


    # --------------------------------------------------------
    # 8.8 ACTUALIZAR CENTROIDES
    # --------------------------------------------------------

    centroides = nuevos_centroides


# ============================================================
# 9. RESULTADO FINAL
# ============================================================

print("\n")
print("======================================================")
print("RESULTADO FINAL")
print("======================================================")


for centroide in centroides:

    print(
        f"\nGrupo {centroide['grupo']}"
    )

    print(
        f"Centroide: {centroide['origen']}"
    )

    print(
        f"Estatura: {centroide['estatura']:.4f}"
    )

    print(
        f"Salario: {centroide['salario']:.4f}"
    )

    print(
        f"Peso: {centroide['peso']:.4f}"
    )

    print(
        f"Masculino: {centroide['masculino']:.4f}"
    )

    print(
        f"Femenino: {centroide['femenino']:.4f}"
    )

    print(
        f"Talla: {centroide['talla_num']:.4f}"
    )


# ============================================================
# 10. MOSTRAR PERSONAS DE CADA GRUPO
# ============================================================

print("\n")
print("======================================================")
print("PERSONAS POR GRUPO")
print("======================================================")


for grupo in range(1, cantidad_grupos + 1):

    print("\n------------- GRUPO", grupo, "-------------")

    for persona in personas:

        if persona["grupo"] == grupo:

            print(
                persona["nombre"],
                "| Estatura:", persona["estatura"],
                "| Salario:", persona["salario"],
                "| Peso:", persona["peso"],
                "| Sexo:", persona["sexo"],
                "| Talla:", persona["talla"]
                  
                  
                  
                  
                  
                  
                  
                  
                         
                         
                )