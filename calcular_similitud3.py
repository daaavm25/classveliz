import math

f1 = input("Dame la primer oracion")
f2 = input("Dame la segundo oracion")

f1= f1.lower().split()
f2= f2.lower().split()

oracion = []
for i in f1+f2:
    if i not in oracion:
        oracion.append(i)

vectora = []
vectorb = []
for i in oracion:
    vectora.append(f1.count(i))
    vectorb.append(f2.count(i))

producto_punto = 0
for i in range (len(vectora)):
    producto_punto += vectora[i] * vectorb[i]

suma_a = 0
suma_b = 0
for i in range (len(vectora)):
    suma_a += vectora[i] ** 2
    suma_b += vectorb[i] ** 2

magnitud_a = math.sqrt(suma_a)
magnitud_b = math.sqrt(suma_b)

similitud = (producto_punto / (magnitud_a * magnitud_b)) * 100
print(f"La similitud es del {similitud}%")