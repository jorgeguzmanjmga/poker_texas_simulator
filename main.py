
from jugador import crear_jugadores
from poker_texas import Partida
from simulaciones import simulacion
from bot import decision_bot, calcular_monto_raise

if __name__ == "__main__":
    nombres = ["Gaby", "Jorge", "Jagger", "Sopa"]
    dineros = [15, 17, 15, 20]
    bots = [True, True, True, True]
    dificultades = [1, 1, 1, 1]
    jugadores = crear_jugadores(nombres, dineros, bots, dificultades)
    partida = Partida(jugadores, modo_debug=True)

    while len(partida.jugadores) > 1:
        print("Repartiendo cartas...")
        partida.repartir_cartas()
        simulacion(partida.fase, partida.jugadores, partida.baraja, partida.comunitarias)
        partida.cobrar_ciegas()

        # Función auxiliar para correr una ronda de apuestas completa en terminal
        def correr_ronda_apuestas():
            partida.iniciar_ronda_apuestas()
            while partida.ronda_apuestas_activa:
                jugador = partida.turno_jugador
                options = partida.decisiones_posibles(jugador)
                partida.mostrar_estado(jugador, options)


                # Auto-check para all-in
                if options == ["fold", "check"]:
                    import time
                    time.sleep(1)
                    partida.avanzar_turno("check")
                    continue

                # Bot o humano
                if jugador.es_bot:
                    decision = decision_bot(jugador, partida.jugadores, options)
                    monto = None
                    if decision == "raise":
                        monto = calcular_monto_raise(partida.maximo_raise(), jugador.prob_victoria, jugador.dificultad_bot)
                    import time
                    time.sleep(1)
                    print(f"{jugador.nombre} hizo {decision}")
                    time.sleep(1)
                else:
                    while True:
                        decision = input("¿Qué eliges? ").lower()
                        if decision in options:
                            break
                    monto = None
                    if decision == "raise":
                        max_raise = partida.maximo_raise()
                        while True:
                            try:
                                monto = int(input(f"¿Cuánto quieres aumentar? min:$1, max:${max_raise} "))
                                if 1 <= monto <= max_raise:
                                    break
                            except ValueError:
                                pass

                partida.avanzar_turno(decision, monto)
            
            return len([j for j in partida.jugadores if j.activo_ronda]) > 1

        if correr_ronda_apuestas():
            for i in range(3):
                partida.siguiente_fase()
                print("Calculando probabilidades...")
                simulacion(partida.fase, partida.jugadores, partida.baraja, partida.comunitarias)
                if not correr_ronda_apuestas():
                    break

        jugadores_activos = [j for j in partida.jugadores if j.activo_ronda]
        if len(jugadores_activos) == 1:
            ganadores = jugadores_activos
        else:
            partida.calcular_mejores_manos()
            ganadores = partida.determinar_ganador()

        partida.repartir_ganancias(ganadores)
        for ganador in ganadores:
            if len(jugadores_activos) == 1:
                print(f"El ganador es {ganador.nombre}")
            else:
              print(f"El ganador es {ganador.nombre} con {ganador.mejor_mano_cartas} — {ganador.mejor_mano_valor[0]}")

        respuesta = None
        while respuesta not in ["x", ""]:
            respuesta = input("Presiona Enter para continuar o X para terminar: ").strip().lower()
        if respuesta == "x":
            break

        partida.eliminar_jugadores()
        partida.reiniciar_ronda()

