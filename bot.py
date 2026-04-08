import random

def decision_bot(jugador, jugadores, options):
    """
    jugador: Objeto jugador
    jugadores: Jugadores de la partida  
    options: Las opciones de decisión que tiene el bot
    Dificultad 1 = tonto, 5 = experto
    """

    jugadores_activos = [j for j in jugadores if j.activo_ronda]
    umbral = 1 / len(jugadores_activos)
    prob_victoria = jugador.prob_victoria
    dificultad = jugador.dificultad_bot

    # probabilidad de usar la info real vs actuar al azar
    # nivel 1: 20% inteligente, nivel 5: 100% inteligente
    prob_inteligente = 0.20 + (dificultad - 1) * 0.20
    u = random.random()

    if u < prob_inteligente:
        # ── MODO INTELIGENTE ──
        ventaja = prob_victoria - umbral  # positivo = ventaja, negativo = desventaja

        if ventaja > 0.20:  # ventaja clara
            # agresividad proporcional a dificultad y ventaja
            prob_raise = ventaja * (0.30 + dificultad * 0.10)
            u2 = random.random()
            if u2 < prob_raise and "raise" in options:
                decision = "raise"
            elif "call" in options:
                decision = "call"
            else:
                decision = "check"

        elif ventaja > 0:  # ventaja leve — conservador
            if "check" in options:
                decision = "check"
            elif "call" in options:
                # bots de mayor nivel son más propensos a call con ventaja leve
                prob_call = 0.30 + dificultad * 0.10
                decision = "call" if random.random() < prob_call else "fold"
            else:
                decision = "fold"

        else:  # desventaja
            if "check" in options:
                # siempre aprovechamos el check gratis
                decision = "check"
            else:
                # bots tontos foldean más, bots listos blufean ocasionalmente
                prob_fold = 0.90 - dificultad * 0.10
                if random.random() < prob_fold:
                    decision = "fold"
                elif "call" in options:
                    decision = "call"
                else:
                    decision = "fold"

    else:
        # ── MODO ALEATORIO (bots tontos caen aquí más seguido) ──
        # evitamos fold si hay check disponible — más realista
        options_sin_fold = [o for o in options if o != "fold"]
        decision = random.choice(options_sin_fold) if options_sin_fold else "fold"

    return decision


def calcular_monto_raise(max_raise, prob_victoria, dificultad=3):
    """
    Bots listos apuestan proporcional a su ventaja.
    Bots tontos apuestan montos más aleatorios y pequeños.
    """
    if max_raise <= 0:
        return 1

    if dificultad >= 4:
        # apuesta proporcional a prob_victoria, entre 20% y 80% del max
        fraccion = 0.20 + prob_victoria * 0.60
        monto = int(max_raise * fraccion)
    elif dificultad == 3:
        # mezcla de proporcional y aleatorio
        if random.random() < 0.5:
            monto = int(max_raise * prob_victoria * 0.5)
        else:
            monto = random.randint(1, max(1, max_raise // 2))
    else:
        # bots tontos apuestan poco y al azar
        monto = random.randint(1, max(1, max_raise // 4))

    return max(1, min(monto, max_raise))