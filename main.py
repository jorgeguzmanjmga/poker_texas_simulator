
from jugador import crear_jugadores
from poker_texas import Partida
import time

if __name__ == "__main__":
    nombres = ["Gaby", "Jorge", "Jagger", "Sopa"]
    dineros = [1000, 1000, 1000, 1000]
    jugadores = crear_jugadores(nombres, dineros)
    partida = Partida(jugadores)

    partida.repartir_cartas()
    partida.cobrar_ciegas()
    if partida.ronda_apuestas():
        for i in range(3):
            partida.siguiente_fase()
            if not partida.ronda_apuestas():
                break

    partida.calcular_mejores_manos()
    ganadores = partida.determinar_ganador()
    for ganador in ganadores:
        print(f"El ganador es {ganador.nombre} con {ganador.mejor_mano_cartas} — {ganador.mejor_mano_valor[0]}")

