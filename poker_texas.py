
from baraja_poker import generar_baraja, revolver_baraja, robar_cartas
from evaluar_poker import mejor_mano_jugador, comparar_manos
from itertools import combinations

class Partida():

    def __init__(self, jugadores, dealer, ciega_chica=5, ciega_grande=10):
        self.jugadores = jugadores
        self.jugador_activos = jugadores.copy()
        self.dealer = dealer
        self.ciega_chica = ciega_chica
        self.ciega_grande = ciega_grande
        self.fase = 0
        self.fase_nombre = "Preflop"
        self.fases = {0:"Preflop", 1:"Flop", 2:"Turn", 3:"River"}
        self.comunitarias = []
        self.pot = 0
        self.baraja = revolver_baraja(generar_baraja())

    def repartir_cartas(self):
        for jugador in self.jugadores:
            jugador.recibir_cartas(self.baraja, 1)
        for jugador in self.jugadores:
            jugador.recibir_cartas(self.baraja, 1)

    def siguiente_fase(self):
        if self.fase == 3:
            print("La partida ya ha terminado")
        else:
            self.fase +=1
            self.fase_nombre = self.fases[self.fase]
            if self.fase == 1:
                self.comunitarias.extend(robar_cartas(self.baraja, 3))
            else:
                self.comunitarias.extend(robar_cartas(self.baraja, 1))

    def calcular_mejores_manos(self):
        for jugador in self.jugadores:
            manos_posibles = []
            for combo in combinations(self.comunitarias+jugador.cartas, 5):
                manos_posibles.append(list(combo))
            jugador.mejor_mano_cartas, jugador.mejor_mano_valor = mejor_mano_jugador(manos_posibles)

    def determinar_ganador(self):
        ganador = self.jugadores[0]
        for jugador in self.jugadores[1:]:
            resultado = comparar_manos(ganador.mejor_mano_valor, jugador.mejor_mano_valor)
            if resultado is not None and resultado != ganador.mejor_mano_valor:
                ganador = jugador

        return ganador

    def determinar_ganador(self):
        ganadores = []
        ganadores.append(self.jugadores[0]) # empezamos considerando 1er jugador como ganador

        # iteremos sobre los demás jugadores
        for jugador in self.jugadores[1:]:
            resultado = comparar_manos(ganadores[0].mejor_mano_valor, jugador.mejor_mano_valor)
            if resultado is None: # empataron, se añadé un ganador
                ganadores.append(jugador)
            elif resultado == jugador.mejor_mano_valor: # hubo mano mejor
                ganadores.clear()
                ganadores.append(jugador)
                
        return ganadores
