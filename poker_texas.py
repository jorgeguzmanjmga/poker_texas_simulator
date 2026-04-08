
from baraja_poker import generar_baraja, revolver_baraja, robar_cartas
from evaluar_poker import mejor_mano_jugador, comparar_manos
from itertools import combinations
import random
import os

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

        # Turnos
        self.turno_jugador = None
        self.turno_orden = []
        self.ronda_apuestas_activa = False
        self.turno_contador = 0  # lo puedes dejar para indexado si quieres

        # NUEVA LÓGICA
        self.contador_turnos = 0
        self.activos_ronda = 0

        self.ultimo_mensaje = ""
        self.indice_turno = 0

        self.mostrar_cartas_showdown = False
        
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

            if self.modo_debug:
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
        monto_cc = min(self.ciega_chica, jug_ciega_chica.dinero)
        jug_ciega_chica.fase_apuesta += monto_cc
        jug_ciega_chica.dinero -= monto_cc
        

        # ciega grande
        monto_cg = min(self.ciega_grande, jug_ciega_grande.dinero)
        jug_ciega_grande.fase_apuesta += monto_cg
        jug_ciega_grande.dinero -= monto_cg

        self.pot +=  monto_cc +  monto_cg
        self.apuesta_minima =  monto_cg


    def siguiente_fase(self):
        self.ultimo_raise = None
        self.apuesta_minima = 0
        for jugador in self.jugadores:
            if jugador.activo_ronda:
                jugador.fase_apuesta = 0

        if self.fase == 3:
            pass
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

        # vacíamos el pot
        self.pot = 0

        return ganancia

    
    def eliminar_jugadores(self):
        for jugador in self.jugadores:
            if jugador.dinero <= 0:
                jugador.activo_juego = False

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
        self.mostrar_cartas_showdown = False  # para que las cartas vuelvan a ocultarse al iniciar nueva ronda...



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

    def siguiente_jugador_activo(self):
        jugadores_activos = [j for j in self.jugadores if j.activo_ronda]

        if len(jugadores_activos) == 1:
            self.ronda_apuestas_activa = False
            return

        n = len(self.turno_orden)

        for _ in range(n):
            jugador = self.turno_orden[self.indice_turno]

            # avanzar índice SIEMPRE
            self.indice_turno = (self.indice_turno + 1) % n

            if jugador.activo_ronda:
                self.turno_jugador = jugador
                return


    def iniciar_ronda_apuestas(self):
        indice_dealer = self.jugadores.index(self.dealer)
        n = len(self.jugadores)

        if self.fase == 0:
            if n == 2:
                indice_inicial = indice_dealer
            else:
                indice_inicial = (indice_dealer + 3) % n
        else:
            indice_inicial = (indice_dealer + 1) % n

        self.turno_orden = self.jugadores[indice_inicial:] + self.jugadores[:indice_inicial]
        self.indice_turno = 0

        # RESET LÓGICA: Seteamos cuántas personas deben actuar en esta vuelta
        self.contador_turnos = 0
        self.activos_ronda = len([j for j in self.jugadores if j.activo_ronda])

        self.ultimo_raise = None
        self.ronda_apuestas_activa = True

        self.siguiente_jugador_activo()

    def avanzar_turno(self, decision, monto=None):
        jugador = self.turno_jugador

        # 1. Contamos el turno que acaba de suceder
        self.contador_turnos += 1

        # 2. Procesamos decisión
        if decision == "fold":
            jugador.activo_ronda = False
            # BUG FIX: NO restamos activos_ronda aquí. 
            # El jugador ya cumplió con su turno al retirarse.

        elif decision == "check":
            pass

        elif decision == "call":
            monto_para_call = self.apuesta_minima - jugador.fase_apuesta
            jugador.dinero -= monto_para_call
            jugador.fase_apuesta += monto_para_call
            self.pot += monto_para_call

        elif decision == "raise":
            if monto is None or monto < 1:
                decision = "call" if "call" in self.decisiones_posibles(jugador) else "check"
            else:
                monto_para_call = self.apuesta_minima - jugador.fase_apuesta
                jugador.dinero -= monto_para_call
                jugador.fase_apuesta += monto_para_call
                self.pot += monto_para_call

                jugador.dinero -= monto
                jugador.fase_apuesta += monto
                self.pot += monto

                self.apuesta_minima += monto
                self.ultimo_raise = jugador

                # Al haber un raise, reiniciamos la vuelta.
                # Ahora sí actualizamos cuántos quedan para cerrar la nueva apuesta.
                self.activos_ronda = len([j for j in self.jugadores if j.activo_ronda])
                self.contador_turnos = 1 

        # Mensaje de log
        self.ultimo_mensaje = f"{jugador.nombre} hizo {decision}"
        if decision == "raise":
            self.ultimo_mensaje += f" (${monto})"

        # 3. Verificamos si solo queda uno en pie (ganador por abandono)
        jugadores_activos = [j for j in self.jugadores if j.activo_ronda]
        if len(jugadores_activos) == 1:
            self.ronda_apuestas_activa = False
            return

        # 4. CONDICIÓN DE SALIDA: ¿Ya hablaron todos los que debían hablar?
        if self.contador_turnos >= self.activos_ronda:
            self.ronda_apuestas_activa = False
            return

        # 5. Si la ronda sigue, buscamos al siguiente
        self.siguiente_jugador_activo()



    
            

 
