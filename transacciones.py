import math

historial = [
    {"monto": 150.0, "estatus": "Aprobada"},
    {"monto": 250.0, "estatus": "Aprobada"},
    {"monto": 350.0, "estatus": "Aprobada"}
]

while True:
    aprobadas = [
        t["monto"] for t in historial
        if t["estatus"] == "Aprobada"
    ]

    monto_ingresado = float(input("\nIngrese el monto de la nueva transacción: "))

    grupo = aprobadas + [monto_ingresado]

    promedio = sum(grupo) / len(grupo)

    varianza = sum((x - promedio) ** 2 for x in grupo) / len(grupo)

    desviacion = math.sqrt(varianza)

    udd = promedio + (desviacion * 1.5)

    if monto_ingresado > udd:
        estatus = "Rechazada"
        print(f"\nTransacción de ${monto_ingresado:.2f}: RECHAZADA")
    else:
        estatus = "Aprobada"
        print(f"\nTransacción de ${monto_ingresado:.2f}: APROBADA")

    print(f"Límite máximo permitido (UDD): ${udd:.2f}")

    historial.append({
        "monto": monto_ingresado,
        "estatus": estatus
    })

    print("\n--- HISTORIAL COMPLETO DE TRANSACCIONES ---")

    for idx, t in enumerate(historial, 1):
        print(
            f"{idx}. Monto: ${t['monto']:.2f} "
            f"| Estatus: {t['estatus']}"
        )

    respuesta = input("\n¿Quieres agregar otro monto? (si/no): ").strip().lower()

    if respuesta != "si":
        break

print("\n--- HISTORIAL COMPLETO DE TRANSACCIONES ---")

for idx, t in enumerate(historial, 1):
    print(
        f"{idx}. Monto: ${t['monto']:.2f} "
        f"| Estatus: {t['estatus']}"
    )

print("\nPrograma finalizado.")