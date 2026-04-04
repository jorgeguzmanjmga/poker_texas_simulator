
# agregar atributo "es_bot" a Jugador

import random 

def decision_bot(jugador, jugadores, options):
    """
    jugador: Objeto jugador
    jugadores: Jugadores de la partida
    options: Las opciones de decisión que tiene el bot
    dificultad: Número del 1 al 5 que definirá inteligencia del bot
    """

    # el bot usará % de victoria según su dificultad
    # 5- 90%, 4 - 70%, 3 - 50%, 2 - 30%, 1 - 10% 
    prob = 0.90 - (5-jugador.dificultad_bot)/5

    # simulamos una uniforme(0,1)
    u = random.random()

    if u < prob: # usará el % de victoria, decidirá inteligente
        # vemos cuantos jugadores activos
        jugadores_activos = [j for j in jugadores if j.activo_ronda]
        # vemos cuanto tenemos que superar para tener ventaja matematica
        umbral = 1/len(jugadores_activos)
        # obtenemos probabilidad de victoria
        prob_victoria = jugador.prob_victoria
        if prob_victoria > umbral: # existe ventaja, hay que aprovecharla
            # hacemos otra simulacion
            u = random.random()
            # usaré la misma prob_victoria como probabilidad de hacer raise
            if u < prob_victoria and "raise" in options:
                decision = "raise"
            elif "call" in options:
                decision = "call"
            elif "check" in options:
                decision = "check"
            else:
                decision = "fold"
        else: # no hay ventaja, seremos pasivos, o check o fold
            if "check" in options:
                decision = "check"
            else:
                decision = "fold"
    else: # no usará el % de victoria, actuará al azar
        decision = random.choice(options)

    return decision


def calcular_monto_raise(max_raise, prob_victoria):
    u = random.random()
    if u < 0.50:
        monto_raise = int(max_raise * prob_victoria)
    else:
        monto_raise = random.randint(1, int(max_raise/2))
    return monto_raise

