
from baraja_poker import generar_baraja, revolver_baraja, robar_cartas
from evaluar_poker import mejor_mano_jugador, comparar_manos
from itertools import combinations, cycle
from bot import decision_bot, calcular_monto_raise
import random
import os
import time

class Partida():

    def __init__(self, jugadores, ciega_chica=5, ciega_grande=10, modo_debug=False):
        
        # Detalles de configuracion
        self.jugadores = jugadores
        self.dealer = random.choice(jugadores)
        self.ciega_chica = ciega_chica
        self.ciega_grande = ciega_grande
        self.modo_debug = modo_debug

        # Fases de juego
        self.baraja = revolver_baraja(generar_baraja())
        self.fase = 0
        self.fase_nombre = "Preflop"
        self.fases = {0:"Preflop", 1:"Flop", 2:"Turn", 3:"River"}
        self.comunitarias = []
        self.pot = 0
        self.apuesta_minima = 0
        self.ultimo_raise = None
        


    def repartir_cartas(self):
        for jugador in self.jugadores:
            jugador.recibir_cartas(self.baraja, 1)
        for jugador in self.jugadores:
            jugador.recibir_cartas(self.baraja, 1)

    def rol_jugador(self, jugador):
        indice_dealer = self.jugadores.index(self.dealer)
        n = len(self.jugadores)
        
        if n == 2:
            es_dealer_cc = jugador == self.jugadores[indice_dealer]
            es_cg = jugador == self.jugadores[(indice_dealer + 1) % n]
            
            roles = []
            if es_dealer_cc:
                roles.append("D/CC")
            if es_cg:
                roles.append("CG")
        else:
            es_dealer = jugador == self.jugadores[indice_dealer % n]
            es_cc = jugador == self.jugadores[(indice_dealer + 1) % n]
            es_cg = jugador == self.jugadores[(indice_dealer + 2) % n]
            
            roles = []
            if es_dealer:
                roles.append("D")
            if es_cc:
                roles.append("CC")
            if es_cg:
                roles.append("CG")
        
        return f"({'/'.join(roles)})" if roles else ""

    def cobrar_ciegas(self):
        indice_dealer = self.jugadores.index(self.dealer)
        n = len(self.jugadores)

        if n == 2:
            jug_ciega_chica = self.jugadores[indice_dealer]
            jug_ciega_grande = self.jugadores[(indice_dealer + 1) % n]
        else:
            jug_ciega_chica = self.jugadores[(indice_dealer + 1) % n]
            jug_ciega_grande = self.jugadores[(indice_dealer + 2) % n]


        # ciega chica
        jug_ciega_chica.fase_apuesta += self.ciega_chica
        jug_ciega_chica.dinero -= self.ciega_chica
        

        # ciega grande
        jug_ciega_grande.fase_apuesta += self.ciega_grande
        jug_ciega_grande.dinero -= self.ciega_grande

        self.pot += self.ciega_chica + self.ciega_grande
        self.apuesta_minima = self.ciega_grande


    def siguiente_fase(self):
        self.ultimo_raise = None
        self.apuesta_minima = 0
        for jugador in self.jugadores:
            if jugador.activo_ronda:
                jugador.fase_apuesta = 0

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
        jugadores_activos = [j for j in self.jugadores if j.activo_ronda]
        ganadores = [jugadores_activos[0]]

        for jugador in jugadores_activos[1:]:
            resultado = comparar_manos(ganadores[0].mejor_mano_valor, jugador.mejor_mano_valor)
            if resultado is None:
                ganadores.append(jugador)
            elif resultado == jugador.mejor_mano_valor:
                ganadores.clear()
                ganadores.append(jugador)

        return ganadores

    def repartir_ganancias(self, ganadores):
        # Contamos cuantos ganadores hay
        num_ganadores = len(ganadores)

        # El pot se dividirá según el número de ganadores
        ganancia = self.pot // num_ganadores

        # Les damos el dinero a los ganadores
        for ganador in ganadores:
            ganador.dinero += ganancia

    
    def eliminar_jugadores(self):
        for jugador in self.jugadores:
            if jugador.dinero <= 0:
                jugador.activo_juego = False
                print(f"El jugador {jugador.nombre} ha sido eliminado")

    def reiniciar_ronda(self):

        # Reestablecemos jugadores activos para la siguiente ronda
        for jugador in self.jugadores:
            if jugador.activo_juego == True:
                jugador.cartas = []
                jugador.mejor_mano_cartas = []
                jugador.mejor_mano_valor = []
                jugador.fase_apuesta = 0 # lo que lleva apostado en la fase activa
                jugador.activo_juego = True
                jugador.activo_ronda = True
        
        # Modificamos el dealer
        
        # Identificamos el indice del dealer actual
        indice_dealer = self.jugadores.index(self.dealer)
        # Asignamos al siguiente jugador
        for i in range(1, 4):
            indice_nuevo_dealer = (indice_dealer + i) % len(self.jugadores)
            self.dealer = self.jugadores[indice_nuevo_dealer]
            # Si el jugador es activo rompemos el ciclo
            if self.dealer.activo_juego == True:
                break

        # Reestablecemos el juego
        self.jugadores = [j for j in self.jugadores if j.activo_juego]
        self.baraja = revolver_baraja(generar_baraja())
        self.fase = 0
        self.fase_nombre = "Preflop"
        self.comunitarias = []
        self.pot = 0
        self.apuesta_minima = 0
        self.ultimo_raise = None



    def decisiones_posibles(self, jugador):
        """
        Función que te dice qué decisiones puedes tomar
        """
        options = ["fold"] # siempre puedes retirarte

        max_raise = self.maximo_raise()
        monto_para_call = self.apuesta_minima - jugador.fase_apuesta

        if jugador.fase_apuesta == self.apuesta_minima:
            options.append("check") 
            if jugador.dinero > 0 and max_raise > 0:
                options.append("raise")
        else: # este caso sí o sí es cuando la apuesta del jugador es menor a la mínima
            if jugador.dinero > monto_para_call:
                options.append("call")
                if max_raise > 0:
                    options.append("raise")
            if jugador.dinero == monto_para_call:
                options.append("call")
        return options
    

    def maximo_raise(self):
        """
        Esta función devuelve el monto de raise máximo que se puede obtener.
        Si ya se ha alcanzado (estamos en posición ALL-IN) devolverá 0
        """

        # jugadores activos
        jugadores_activos = [j for j in self.jugadores if j.activo_ronda]

        # max raises lista vacía
        max_raises = []
        for jugador in jugadores_activos:
            monto_para_call = self.apuesta_minima - jugador.fase_apuesta
            if jugador.dinero >  monto_para_call:
                raise_max_jugador = jugador.dinero - monto_para_call 
                max_raises.append(raise_max_jugador)

        # basta con que un jugador no pueda hacer raise para que el raise sea 0 (no se pueda)
        if len(max_raises) == len(jugadores_activos):
            max_raise = min(max_raises)
        else:
            max_raise = 0
        
        return max_raise



    def tomar_decision(self, jugador, options):

        # Caso donde alguien hizo ALL IN y no tiene caso elegir
        # es obvio que tienes que hacer check
        if options == ["fold", "check"]:
            decision = "check"
            return decision

        decision = None

        # Si sólo queda un jugador en la ronda, quiero que en automático haga check
        jugadores_activos = [j for j in self.jugadores if j.activo_ronda]
        if len(jugadores_activos) == 1:
            return "check" if "check" in options else "call"

        while decision not in options:
            # distinguimos jugador de bot
            if jugador.es_bot: # bot
                decision = decision_bot(jugador, self.jugadores, options)
            else:    # jugador
                decision = input("¿Qué eliges?").lower()
        
        if decision == "fold":
            jugador.activo_ronda = False
        elif decision == "check":
            pass
        elif decision == "raise":
            # Cuando hacemos raise primero hacemos lo equivalente a hacer call
            monto_para_call = self.apuesta_minima - jugador.fase_apuesta
            jugador.dinero -= monto_para_call
            jugador.fase_apuesta += monto_para_call
            self.pot += monto_para_call

            # Luego le preguntamos al jugador, ¿Cuánto quiere aumentar la apuesta?
            # Debe ser un entero entre
            # $1 y el monto máximo que pueden poner los demás jugadores
            
            # El raise máximo
            max_raise = self.maximo_raise()
            monto_raise = None

            while monto_raise is None:
                try:
                    print(f"¿Cuánto quieres aumentar? min:$1, max:${max_raise}")
                    if jugador.es_bot: # bot
                        monto_raise = calcular_monto_raise(max_raise, jugador.prob_victoria)
                    else:    # jugador
                        monto_raise = int(input())
                    
                    if monto_raise < 1 or monto_raise > max_raise:
                        monto_raise = None
                except ValueError:
                    pass
                
            jugador.dinero -= monto_raise
            jugador.fase_apuesta += monto_raise
            self.pot += monto_raise
            self.apuesta_minima += monto_raise
            self.ultimo_raise = jugador
        elif decision == "call":
            monto_para_call = self.apuesta_minima - jugador.fase_apuesta
            jugador.dinero -= monto_para_call
            jugador.fase_apuesta += monto_para_call
            self.pot += monto_para_call
        
        time.sleep(4)
        print(f"{jugador.nombre} hizo {decision}")
        time.sleep(2)
        return decision
    
    def mostrar_estado(self, jugador_turno, options):
        os.system('cls' if os.name == 'nt' else 'clear')
        
        # 1. ESTADO DE LA PARTIDA
        ultimo_raise_str = f"{self.ultimo_raise.nombre} (+${self.apuesta_minima})" if self.ultimo_raise else "Ninguno"
        print(f"\n{'='*60}")
        print(f"  FASE: {self.fase_nombre}   |   POT: ${self.pot}   |   ÚLTIMO RAISE: {ultimo_raise_str}")
        print(f"{'='*60}")

        # 2. CARTAS COMUNITARIAS
        cartas_mesa = [f"[ {c} ]" for c in self.comunitarias]
        while len(cartas_mesa) < 5:
            cartas_mesa.append("[ ?? ]")
        print(f"\n  MESA: {' '.join(cartas_mesa)}\n")

        # 3. TABLA DE JUGADORES
        print(f"  {'Nombre':<10} {'Rol':<6} {'Estado':<8} {'Dinero':<8} {'Apostado':<10} {'Call':<6} {'Cartas':<16} {'Win%':<6}")
        print(f"  {'-'*74}")
        for jugador in self.jugadores:
            rol = self.rol_jugador(jugador)
            estado = "Activo" if jugador.activo_ronda else "Fold"
            call = max(0, self.apuesta_minima - jugador.fase_apuesta)

            if self.modo_debug == True:
                cartas = f"[{' '.join(jugador.cartas)}]"
                win = f"{jugador.prob_victoria:.1%}"
            else:
                cartas = f"[{' '.join(jugador.cartas)}]" if jugador == jugador_turno else "[?? ??]"
                win = f"{jugador.prob_victoria:.1%}" if jugador == jugador_turno else "-"
            
            print(f"  {jugador.nombre:<10} {rol:<6} {estado:<8} ${jugador.dinero:<7} ${jugador.fase_apuesta:<9} ${call:<5} {cartas:<16} {win:<6}")
        print(f"  {'-'*74}")

        # 4. TURNO ACTUAL
        print(f"\n{'='*60}")
        print(f"  TURNO: {jugador_turno.nombre}")
        print(f"  Opciones:")
        for i, option in enumerate(options, 1):
            if option == "call":
                print(f"    {i}) Call ${self.apuesta_minima - jugador_turno.fase_apuesta}")
            elif option == "raise":
                print(f"    {i}) Raise (mín: ${self.apuesta_minima + 1})")
            else:
                print(f"    {i}) {option.capitalize()}")
        print(f"{'='*60}\n")


    def ronda_apuestas(self):
        
        # Identificamos el indice del dealer
        indice_dealer = self.jugadores.index(self.dealer)
        
        # Con base al indice del dealer definimos el primer jugador que debe actuar (según la fase)
        if self.fase == 0:
            if len(self.jugadores) == 2: # caso particular solo tenemos 2 jugadores, inicia el dealer
                indice_inicial = indice_dealer  # dealer actúa primero
            else:
                indice_inicial = (indice_dealer + 3) % len(self.jugadores)
        else:
            indice_inicial = (indice_dealer + 1) % len(self.jugadores)

        # Creamos una lista con los mismos jugadores reordenados para que inicie con el correcto
        orden = self.jugadores[indice_inicial:] + self.jugadores[:indice_inicial]
        
        # creamos un objeto ciclo para iterar turno por turno
        ciclo = cycle(orden)
        
        # Dado que es una nueva ronda el ultimo raise debe reestablecerse
        self.ultimo_raise = None

        # Variable turnos nos servirá para saber en qué momento han participado (tomado decisión) todos
        turnos = 0

        # Medimos jugadores activos al iniciar la ronda (que tenga sentido con turnos)
        jugadores_activos = [j for j in self.jugadores if j.activo_ronda]
        num_activos = len(jugadores_activos)
        while True:
            # Empezamos con el jugador que sigue en el ciclo
            jugador = next(ciclo)
            
            # el jugador no está activo, pasamos al siguiente
            if not jugador.activo_ronda:
                continue

            # Aumentamos el contador de turnos
            turnos += 1

            # Primero verificar que todos hayan jugado
            if turnos > num_activos:
                # nadie hizo raise
                if self.ultimo_raise == None: 
                    return True
                else: 
                    # alguien hizo raise, checa que regresó al mismo jugador
                    if self.ultimo_raise == jugador:
                        return True    
            # ya sólo queda un jugador, entonces no tiene caso ronda apuestas 
            if len(jugadores_activos) == 1: 
                return False
            
            
            # Calculamos las opciones posibles para el jugador activo
            options = self.decisiones_posibles(jugador)

            # Usamos la función mostrar estado para visualizar y jugar
            self.mostrar_estado(jugador, options)

            # Guardamos la decisión tomada
            decision = self.tomar_decision(jugador, options)

            # Si la decisión es raise hay que actualizar al ultimo raiser
            if decision == "raise":
                self.ultimo_raise = jugador
    
            

 
