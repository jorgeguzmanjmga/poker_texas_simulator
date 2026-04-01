
from jugador import crear_jugadores
from poker_texas import Partida
from simulaciones import simulacion

if __name__ == "__main__":
    nombres = ["Gaby", "Jorge", "Jagger", "Sopa"]
    dineros = [1000, 1000, 1000, 1000]
    #nombres = ["Gaby", "Jorge"]
    #dineros = [500, 500]
    jugadores = crear_jugadores(nombres, dineros)
    partida = Partida(jugadores)

    while len(partida.jugadores) > 1:
        print("Repartiendo cartas...")
        partida.repartir_cartas()
        # Corremos la simulacion para actualizar probabilidades de victoria
        simulacion(partida.fase, partida.jugadores, partida.baraja, partida.comunitarias)
        partida.cobrar_ciegas()
        if partida.ronda_apuestas():
            for i in range(3):
                partida.siguiente_fase()
                print("Calculando probabilidades...")
                simulacion(partida.fase, partida.jugadores, partida.baraja, partida.comunitarias)
                if not partida.ronda_apuestas():
                    break

        partida.calcular_mejores_manos()
        ganadores = partida.determinar_ganador()
        partida.repartir_ganancias(ganadores)
        for ganador in ganadores:
            print(f"El ganador es {ganador.nombre} con {ganador.mejor_mano_cartas} — {ganador.mejor_mano_valor[0]}")
        
        respuesta = None
        while respuesta not in ["x", ""]:
            respuesta = input("Presiona Enter para continuar o X para terminar: ").strip().lower()
        if respuesta == "x":
            break

        partida.eliminar_jugadores()
        partida.reiniciar_ronda()
    

