# contexto, para hacer las simulaciones, la información que tengo es la siguiente:
# - cartas comunitarias
# jugadores (con sus respectivas cartas)
# la baraja actual
# fase

# qué tengo que hacer? hacer un numero determinado de simulaciones, digamos 
# el num de simulaciones dependera de la fase
# preflop - 5000
# flop, turn - 2000
# river - 1000

# Cómo hago el cálculo de probabilidad?
# para cada jugador
# necesito el num de simulaciones
# el # de veces que gano cada jugador
# puedo hacer las simulaciones y un contador para cada jugador
# esta probabilidad puede ser una propiedad del jugador "prob_victoria"

from poker_texas import Partida
import copy



def simulacion(partida):
    if partida.fase == 0: #preflop
        n_sim = 5000
        cartas_restantes = 5
    elif partida.fase == 1: #flop
        n_sim = 2000
        cartas_restantes = 2
    elif partida.fase == 2: #turn
        n_sim = 2000
        cartas_restantes = 1
    elif partida.fase == 3: #river
        n_sim = 1000
        cartas_restantes = 0
    victorias_por_jugador = [0, 0, 0, 0]
    for i in range(n_sim):
        partida_simulada = copy.deepcopy(partida) # será lento... 
        #necesitamos los métodos de partida pero sin tener que hacer tanto desmadre...



    









if __name__ == "__main__":
    print("hola")