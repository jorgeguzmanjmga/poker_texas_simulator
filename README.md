# ♠️ Texas Hold'em Simulator

Simulador interactivo de Poker Texas Hold'em construido con Python y Streamlit. Juega contra bots con distintos niveles de dificultad, con probabilidades de victoria calculadas en tiempo real mediante simulaciones Monte Carlo.

## Archivos

| Archivo | Descripción |
|---|---|
| `app.py` | Punto de entrada. Maneja el flujo de la aplicación y los estados de la UI con Streamlit. |
| `poker_texas.py` | Lógica principal del juego: rondas, apuestas, fases, turnos y determinación del ganador. |
| `jugador.py` | Definición de la clase `Jugador` con sus atributos (cartas, dinero, estado, etc.). |
| `bot.py` | Lógica de decisión de los bots según su nivel de dificultad y probabilidad de victoria. |
| `simulaciones.py` | Cálculo de probabilidades de victoria mediante simulaciones Monte Carlo. |
| `baraja_poker.py` | Generación, barajado y robo de cartas de la baraja. |
| `evaluar_poker.py` | Evaluación y comparación de manos de poker. |
| `ui.py` | Componentes visuales de la mesa, cartas y jugadores en Streamlit. |

## Cómo ejecutar localmente

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Modo Debug

Al iniciar la partida puedes activar el **Modo Debug** para ver las cartas y probabilidades de victoria de todos los jugadores en tiempo real.
