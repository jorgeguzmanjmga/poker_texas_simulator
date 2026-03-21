import random

def generar_baraja():
    baraja = []
    palos = ["♠", "♥", "♦", "♣"]
    cartas = ["2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K", "A"]

    for palo in palos:
        for carta in cartas:
            baraja.append(carta+palo)
    return baraja

def revolver_baraja(baraja):
    random.shuffle(baraja)
    return baraja

def robar_cartas(baraja, n):
    cartas_robadas = [baraja.pop() for _ in range(n)]
    return cartas_robadas

# Definimos el valor de cada carta carta
def carta_valor(carta):
    valores = {
    "2": 2,
    "3": 3,
    "4": 4,
    "5":5,
    "6":6,
    "7":7,
    "8":8,
    "9":9,
    "10": 10,
    "J": 11,
    "Q": 12,
    "K": 13,
    "A": 14
    }
    valor = valores[carta[:-1]]
    return valor