from collections import Counter
from baraja_poker import carta_valor

# Necesitamos detectar qué categoría tiene una mano determinada

# 1. Escalera de color
def es_escalera_color(mano):
    return es_color(mano) and es_escalera(mano) 

# 2. Poker
def es_poker(mano):
    valores = [carta_valor(carta) for carta in mano]
    if len(set(valores)) != 2:
        return False
    for valor in set(valores):
        if valores.count(valor) == 4:
            return True
    return False

# 3. Full House
def es_full_house(mano):
    valores = [carta_valor(carta) for carta in mano]
    if len(set(valores)) != 2:
        return False
    for valor in set(valores):
        if valores.count(valor) == 3:
            return True
    return False

# 4. Color, todas las cartas del mismo palo (basta con que una no coincida)
def es_color(mano):
    palo = mano[0][-1]
    for carta in mano:
        if carta[-1] != palo:
            return False
    return True

# 5. Escalera
def es_escalera(mano):
    valores = sorted(carta_valor(carta) for carta in mano)

    if len(set(valores)) != 5:
        return False

    if valores[-1] - valores[0] == 4:
        return True

    # caso A2345
    if valores == [2,3,4,5,14]:
        return True
    return False

# 6. Trío
def es_trio(mano):
    valores = [carta_valor(carta) for carta in mano]
    if len(set(valores)) != 3:
        return False
    for valor in set(valores):
        if valores.count(valor) == 3:
            return True
    return False

# 7. 2 pares
def es_dos_pares(mano):
    valores = [carta_valor(carta) for carta in mano]
    if len(set(valores)) != 3:
        return False
    pares = 0
    for valor in set(valores):
        if valores.count(valor) == 2:
            pares +=1
    if pares == 2:
        return True
    else:
        return False
    
# 8. 1 par
def es_par(mano):
    valores = [carta_valor(carta) for carta in mano]
    if len(set(valores)) != 4:
        return False
    pares = 0
    for valor in set(valores):
        if valores.count(valor) == 2:
            pares +=1
    if pares == 1:
        return True
    else:
        return False
    
# 9. Carta alta
# será sólo el caso restante, se omite y se implementa en evaluar_mano()



def evaluar_mano(mano):

    valores = sorted([carta_valor(carta) for carta in mano], reverse=True)
    conteo = Counter(valores)

    if es_escalera_color(mano):
        if valores == [14,5,4,3,2]:
            valor_escalera = 5
        else:
            valor_escalera = valores[0]
        return ("Escalera de color", 9, [valor_escalera])

    elif es_poker(mano):
        poker = [v for v,c in conteo.items() if c == 4][0]
        kicker = [v for v,c in conteo.items() if c == 1][0]
        return ("Poker", 8, [poker, kicker])

    elif es_full_house(mano):
        trio = [v for v,c in conteo.items() if c == 3][0]
        par = [v for v,c in conteo.items() if c == 2][0]
        return ("Full House", 7, [trio, par])

    elif es_color(mano):
        return ("Color", 6, valores)

    elif es_escalera(mano):
        if valores == [14,5,4,3,2]:
            valor_escalera = 5
        else:
            valor_escalera = valores[0]
        return ("Escalera", 5, [valor_escalera])

    elif es_trio(mano):
        trio = [v for v,c in conteo.items() if c == 3][0]
        kickers = sorted([v for v,c in conteo.items() if c == 1], reverse=True)
        return ("Trio", 4, [trio] + kickers)

    elif es_dos_pares(mano):
        pares = sorted([v for v,c in conteo.items() if c == 2], reverse=True)
        kicker = [v for v,c in conteo.items() if c == 1][0]
        return ("Dos pares", 3, pares + [kicker])

    elif es_par(mano):
        par = [v for v,c in conteo.items() if c == 2][0]
        kickers = sorted([v for v,c in conteo.items() if c == 1], reverse=True)
        return ("Par", 2, [par] + kickers)

    else:
        return ("Carta alta", 1, valores)




def mejor_mano_jugador(manos_posibles):
    
    manos_evaluadas = [(mano, evaluar_mano(mano)) for mano in manos_posibles]
    
    mejor_cartas, mejor_evaluacion = manos_evaluadas[0]
    
    for cartas, evaluacion in manos_evaluadas[1:]:
        resultado = comparar_manos(mejor_evaluacion, evaluacion)
        if resultado is not None and resultado == evaluacion:
            mejor_evaluacion = evaluacion
            mejor_cartas = cartas

    return mejor_cartas, mejor_evaluacion



def comparar_manos(mano_1, mano_2, verbose=False):

    if mano_1[1] > mano_2[1]:
        if verbose:
            print(f"Mano 1 gana con {mano_1[0]}")
        return mano_1

    elif mano_1[1] < mano_2[1]:
        if verbose:
            print(f"Mano 2 gana con {mano_2[0]}")
        return mano_2

    else:
        if verbose:
            print("Procedemos a desempatar")

        for i in range(len(mano_1[2])):

            if mano_1[2][i] > mano_2[2][i]:
                if verbose:
                    print(f"Mano 1 gana con {mano_1[0]}")
                return mano_1

            elif mano_1[2][i] < mano_2[2][i]:
                if verbose:
                    print(f"Mano 2 gana con {mano_2[0]}")
                return mano_2
        if verbose:
            print("Empate total")
        return None