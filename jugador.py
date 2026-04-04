
from baraja_poker import robar_cartas

class Jugador():

    def __init__(self, id, nombre, dinero, es_bot = False, dificultad_bot = None):
        self.id = id
        self.nombre = nombre
        self.dinero = dinero
        self.cartas = []
        self.mejor_mano_cartas = []
        self.mejor_mano_valor = []
        self.fase_apuesta = 0 # lo que lleva apostado en la fase activa
        self.activo_juego = True
        self.activo_ronda = True
        self.es_bot = es_bot
        self.dificultad_bot = dificultad_bot

        self.victorias_simuladas = 0
        self.prob_victoria = 0
        

    def recibir_cartas(self, baraja, n=2):
        self.cartas.extend(robar_cartas(baraja, n))

    def mostrar_mano(self):
        return f"Las cartas de {self.nombre} son {self.cartas}"
        
def crear_jugadores(nombres:list, dineros:list, bots:list, dificultades:list):
    jugadores = []
    for i in range(len(nombres)):
        jugadores.append(Jugador(id=i+1, nombre=nombres[i], dinero=dineros[i], es_bot=bots[i], dificultad_bot=dificultades[i]))
    return jugadores

