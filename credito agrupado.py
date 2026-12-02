import random
import math

CAMPOS = ["estatura", "salario", "peso", "masculino", "femenino", "talla_num"]
TALLAS_MAP = {"c": 1, "m": 2, "g": 3}
ITER_MAX, TOLERANCIA, K_VECINOS = 10, 0.0001, 3

# ----------------------------------------------------------
# 1. GENERAR PERSONAS Y REGISTRAR NUEVA
# ----------------------------------------------------------
random.seed(10)
personas = []

for i in range(1, 106):
    sexo, talla = random.choice(["m", "f"]), random.choice(["c", "m", "g"])
    personas.append({
        "nombre": f"Persona {i}",
        "estatura": random.randint(150, 190),
        "salario": random.randint(4000, 10000),
        "peso": random.randint(45, 95),
        "sexo": sexo, "talla": talla,
        "paga": random.choice(["si", "no"]),
        "masculino": 1 if sexo == "m" else 0,
        "femenino": 1 if sexo == "f" else 0,
        "talla_num": TALLAS_MAP[talla]
    })

print("\n" + "=" * 100)
print(" REGISTRO DE NUEVA PERSONA ".center(100, "="))
print("=" * 100)

def pedir_num(msg, es_int=False):
    while True:
        try: return int(input(msg)) if es_int else float(input(msg))
        except ValueError: print("  -> Ingrese un valor válido.")

sexo_n = input("Sexo (m/f): ").strip().lower() or "m"
talla_n = input("Talla (c/m/g): ").strip().lower() or "m"

nueva = {
    "nombre": input("Nombre: ").strip() or "Nueva Persona",
    "estatura": pedir_num("Estatura (cm): "),
    "salario": pedir_num("Salario: "),
    "peso": pedir_num("Peso (kg): "),
    "sexo": sexo_n, "talla": talla_n,
    "masculino": 1 if sexo_n == "m" else 0,
    "femenino": 1 if sexo_n == "f" else 0,
    "talla_num": TALLAS_MAP.get(talla_n, 2)
}

# ----------------------------------------------------------
# 2. NORMALIZACIÓN MIN-MAX
# ----------------------------------------------------------
minimos = {c: min(p[c] for p in personas) for c in CAMPOS}
maximos = {c: max(p[c] for p in personas) for c in CAMPOS}

def norm(val, c):
    v_min, v_max = minimos[c], maximos[c]
    return (val - v_min) / (v_max - v_min) if v_max != v_min else 0.0

for p in personas:
    p["norm"] = {c: norm(p[c], c) for c in CAMPOS}
nueva["norm"] = {c: norm(nueva[c], c) for c in CAMPOS}

# ----------------------------------------------------------
# 3. ENTRADA DE GRUPOS (k)
# ----------------------------------------------------------
total = len(personas)
while True:
    try:
        k = int(input(f"\n¿Cuántos grupos desea crear? (2 a {total - 3}): "))
        if 2 <= k <= (total - 3): break
        print(f"  -> Elige entre 2 y {total - 3}.")
    except ValueError: print("  -> Ingresa un entero válido.")

# ----------------------------------------------------------
# 4. CENTROIDES INICIALES
# ----------------------------------------------------------
centroides = [{c: personas[idx]["norm"][c] for c in CAMPOS} 
              for idx in random.sample(range(total), k)]

def dist_euclidiana(a, b):
    return math.sqrt(sum((a[c] - b[c]) ** 2 for c in CAMPOS))

# ----------------------------------------------------------
# 5. CICLO K-MEANS ITERATIVO
# ----------------------------------------------------------
historial = []

for it in range(1, ITER_MAX + 1):
    print("\n" + "#" * 120)
    print(f" ITERACIÓN {it} ".center(120, "#"))
    print("#" * 120)

    # 5.1 Asignación a centroides
    for p in personas:
        dists = [dist_euclidiana(p["norm"], cg) for cg in centroides]
        p["distancias"] = dists
        p["dist_min"] = min(dists)
        p["grupo"] = dists.index(p["dist_min"]) + 1

    # 5.2 Tabla de asignaciones (primeras 15 personas para resumir visualización)
    print("\n--- DISTANCIAS Y ASIGNACIÓN POR PERSONA (Muestra de personas) ---")
    enc = f"{'Nombre':<14}{'Dist_min':>10}  " + "".join(f"{'d'+str(g):>10}" for g in range(1, k+1)) + f"  {'Grupo':>7}  {'Paga':>6}"
    print(enc + "\n" + "-" * len(enc))
    for p in personas[:15]:
        d_str = "".join(f"{d:>10.4f}" for d in p["distancias"])
        print(f"{p['nombre']:<14}{p['dist_min']:>10.4f}  {d_str}  {p['grupo']:>7}  {p['paga']:>6}")
    print("... (resto de personas asignadas en segundo plano)")

    # 5.3 Recalcular centroides
    nuevos_centroides = []
    for g in range(1, k + 1):
        m = [p for p in personas if p["grupo"] == g]
        if m:
            nuevos_centroides.append({c: sum(p["norm"][c] for p in m) / len(m) for c in CAMPOS})
        else:
            nuevos_centroides.append(centroides[g - 1])

    # 5.4 Congruencia de grupos
    print("\n--- GRUPO DE CONGRUENCIA (paga SI/NO) ---")
    for g in range(1, k + 1):
        m = [p for p in personas if p["grupo"] == g]
        si = sum(1 for p in m if p["paga"] == "si")
        no = len(m) - si
        pct = (si / len(m) * 100) if m else 0
        print(f"  Grupo {g}: {len(m):>3} personas | SI={si:>3}  NO={no:>3} ({pct:5.1f}% paga)")

    historial.append([dict(cg) for cg in nuevos_centroides])

    # 5.5 Convergencia
    cambio_max = max(abs(nuevos_centroides[i][c] - centroides[i][c]) for i in range(k) for c in CAMPOS)
    print(f"\n>>> Cambio máximo en centroides: {cambio_max:.6f}")
    
    centroides = nuevos_centroides
    if cambio_max < TOLERANCIA:
        print(f">>> Convergencia alcanzada en la iteración {it}.")
        break

# ----------------------------------------------------------
# 6. EVALUACIÓN DE LA NUEVA PERSONA CON CENTROIDES FINALES Y KNN
# ----------------------------------------------------------
print("\n" + "=" * 120)
print(" EVALUACIÓN DE LA NUEVA PERSONA ".center(120, "="))
print("=" * 120)

dists_nueva = [dist_euclidiana(nueva["norm"], cg) for cg in centroides]
grupo_nuevo = dists_nueva.index(min(dists_nueva)) + 1

print(f"Persona evaluada: {nueva['nombre']}")
print(f"Grupo asignado   : {grupo_nuevo} (Distancia mínima: {min(dists_nueva):.4f})")

# KNN
vecinos = sorted(personas, key=lambda p: dist_euclidiana(nueva["norm"], p["norm"]))[:K_VECINOS]
votos_si = sum(1 for v in vecinos if v["paga"] == "si")
votos_no = K_VECINOS - votos_si

print(f"\n--- KNN: {K_VECINOS} VECINOS MÁS CERCANOS ---")
for v in vecinos:
    print(f"  {v['nombre']:<14} | Grupo={v['grupo']} | Paga={v['paga']}")

print("\n" + "=" * 120)
print(" RESULTADO FINAL ".center(120, "="))
print("=" * 120)
print(f"  Votos KNN -> SI: {votos_si} | NO: {votos_no}")

if votos_si > votos_no:
    print("\n  >>> PREDICCIÓN: SI PAGA <<<")
elif votos_no > votos_si:
    print("\n  >>> PREDICCIÓN: NO PAGA <<<")
else:
    # Desempate por congruencia del grupo
    m_grupo = [p for p in personas if p["grupo"] == grupo_nuevo]
    si_g = sum(1 for p in m_grupo if p["paga"] == "si")
    print("\n  >>> EMPATE EN KNN. Desempate por congruencia de grupo -> " + 
          ("SI PAGA" if si_g >= len(m_grupo)/2 else "NO PAGA") + " <<<")

print("\n" + "=" * 120)
print(" FIN DEL PROGRAMA ".center(120, "="))
print("=" * 120)