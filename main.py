
from jugador import Jugador
from poker_texas import Partida
import random
import time

if __name__ == "__main__":
    Gaby = Jugador(1, "Gaby", 1000)
    Jorge = Jugador(2, "Jorge", 2000)
    Jagger = Jugador(3, "Jagger", 1500)

    jugadores = [Gaby, Jorge, Jagger]
    dealer = random.choice(jugadores)
    partida = Partida(jugadores, dealer) 

    print(partida.fase_nombre)
    partida.repartir_cartas()
    for jugador in jugadores:
        print(jugador.mostrar_mano())

    for i in range(3):
        time.sleep(1)
        partida.siguiente_fase()
        print(partida.fase_nombre)
        print("Cartas comunitarias")
        print(partida.comunitarias)

    partida.calcular_mejores_manos()
    for jugador in jugadores:
        print(f"Mejor mano de {jugador.nombre} es {jugador.mejor_mano_cartas} con valor {jugador.mejor_mano_valor}")

    
    ganadores = partida.determinar_ganador()
    for ganador in ganadores:
        print(f"El ganador es {ganador.nombre} con {ganador.mejor_mano_cartas}")


# PROXIMOS PASOS

# 1. IMPLEMENTAR MECÁNICA DE JUEGO TEXAS HOLD EM
"""
DINAMICA DEL TEXAS HOLD EM

CONFIGURACIONES
- numero de jugadores
- el tema de la ciega chica y ciega grande (no me queda claro 
si siempre es una chica y una grande, esto me gustaría dejarlo simple) y sus montos
- si habrá restricciones de apuestas (consideraría que no)
- cuando terminaría el juego
- los montos con los que iniciaría cada jugador

JUEGO
- elección del dealer inicial (aleatoria)
- reparto de las cartas (2 por jugador)
- opción de pasar, call, raise
- configurar el preflop, flop, turn, river
- necesitamos saber cual es la mano que tiene cada jugador 
(la que maximiza su puntaje de todas las posibles) supongo esto al finalizar el river
- reparto de ganancias
- manejar casos donde uno tiene mas dinero que el otro pero 
sí quiere participar, habría que dividir la apuesta de alguna manera
"""

# 2. VER SI LE METEREMOS IA

# 3. AGREGARLE LO DE LAS SIMULACIONES PARA TENER LOS % EN TIEMPO REAL

# 4. VER COMO PODEMOS HACERLO DE FORMA GRÁFICA PARA JUGARLO

# 5. CONTROL DE VERSIONES CON git/GITHUB PARA SUBIR Y HACER PUSH, HACER PROYECTO Y 
# ARCHIVO .MD , requirements. txt
# .gitignore
# 5. DESPLEGARLO EN STREAMLIT ! para ahorrarnos back y front