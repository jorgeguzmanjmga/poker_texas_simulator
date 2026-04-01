
from baraja_poker import robar_cartas

class Jugador():

    def __init__(self, id, nombre, dinero):
        self.id = id
        self.nombre = nombre
        self.dinero = dinero
        self.cartas = []
        self.mejor_mano_cartas = []
        self.mejor_mano_valor = []
        self.fase_apuesta = 0 # lo que lleva apostado en la fase activa
        self.activo_juego = True
        self.activo_ronda = True

        self.victorias_simuladas = 0
        self.prob_victoria = 0
        

    def recibir_cartas(self, baraja, n=2):
        self.cartas.extend(robar_cartas(baraja, n))

    def mostrar_mano(self):
        return f"Las cartas de {self.nombre} son {self.cartas}"
        
def crear_jugadores(nombres:list, dineros:list):
    jugadores = []
    for i in range(len(nombres)):
        jugadores.append(Jugador(id=i+1, nombre=nombres[i], dinero=dineros[i]))
    return jugadores

