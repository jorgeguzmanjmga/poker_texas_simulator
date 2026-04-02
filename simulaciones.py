
from baraja_poker import robar_cartas, revolver_baraja
from itertools import combinations
from evaluar_poker import mejor_mano_jugador, comparar_manos
import random

# nos robamos los metodos utiles de Partida() reescritos como funciones para usarlos acá
# tal vez pudimos sacar estas funciones y llevarlas a evaluar_poker... quitando peso de partida
# y evitando redundancia en este código (lo dejaremos como un futuro fix por su irrelevancia)

def calcular_mejores_manos(jugadores, comunitarias):
    for jugador in jugadores:
        manos_posibles = []
        for combo in combinations(comunitarias+jugador.cartas, 5):
            manos_posibles.append(list(combo))
        jugador.mejor_mano_cartas, jugador.mejor_mano_valor = mejor_mano_jugador(manos_posibles)


def determinar_ganador(jugadores):
    jugadores_activos = [j for j in jugadores if j.activo_ronda]
    ganadores = [jugadores_activos[0]]

    for jugador in jugadores_activos[1:]:
        resultado = comparar_manos(ganadores[0].mejor_mano_valor, jugador.mejor_mano_valor)
        if resultado is None:
            ganadores.append(jugador)
        elif resultado == jugador.mejor_mano_valor:
            ganadores.clear()
            ganadores.append(jugador)

    return ganadores



    
def simulacion(fase, jugadores, baraja, comunitarias):

    # Definimos número simulaciones y  cartas restantes por fase
    if fase == 0: #preflop
        n_sim = 1000
        cartas_restantes = 5
    elif fase == 1: #flop
        n_sim = 500
        cartas_restantes = 2
    elif fase == 2: #turn
        n_sim = 500
        cartas_restantes = 1
    elif fase == 3: #river
        n_sim = 300
        cartas_restantes = 0
    
    # reseteamos probabilidades
    for jugador in jugadores:
        jugador.prob_victoria = 0


    jugadores_activos = [j for j in jugadores if j.activo_ronda]
    # evitamos simular si ya solo queda uno (optimización)
    if len(jugadores_activos) <= 1:
        for jugador in jugadores:
            if jugador.activo_ronda:
                jugador.prob_victoria = 1.0
            else:
                jugador.prob_victoria = 0.0
        return

    # reseteamos simulaciones hechas anteriormente
    for jugador in jugadores:
        jugador.victorias_simuladas = 0

    for i in range(n_sim):

        
        # Creamos copias de baraja y comunitarias para no afectar la partida real
        baraja_copia = baraja.copy()
        random.shuffle(baraja_copia)
        comunitarias_copia = comunitarias.copy()

        # vamos a simular el resto de la partida
        # usaremos variable cartas restantes y la baraja de la partida para añadir a comunitarias
        cartas_robadas = robar_cartas(baraja_copia, cartas_restantes)
        comunitarias_copia.extend(cartas_robadas)

        # obtener ganadores (la funcion hace doble validacion de que este activo, no afecta...)
        calcular_mejores_manos(jugadores_activos, comunitarias_copia)
        ganadores = determinar_ganador(jugadores_activos)

        # ciclo final, si el jugador está en la lista de ganadores entonces aumenta su contador en 1...
        for jugador in jugadores_activos:
            num_ganadores = len(ganadores)
            if jugador in ganadores:
                jugador.victorias_simuladas += 1/num_ganadores
    # cuando salgamos del ciclo calculemos probabilidad como # victorias simuladas entre numero simulaciones (frecuencia)
    for jugador in jugadores_activos:
        jugador.prob_victoria = jugador.victorias_simuladas / n_sim





