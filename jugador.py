
from baraja_poker import robar_cartas

class Jugador():

    def __init__(self, id, nombre, dinero):
        self.id = id
        self.nombre = nombre
        self.dinero = dinero
        self.cartas = []
        self.mejor_mano_cartas = []
        self.mejor_mano_valor = []

    def recibir_cartas(self, baraja, n=2):
        self.cartas.extend(robar_cartas(baraja, n))

    def mostrar_mano(self):
        return f"Las cartas de {self.nombre} son {self.cartas}"
        
