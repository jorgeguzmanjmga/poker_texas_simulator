import streamlit as st
import random
from jugador import crear_jugadores
from poker_texas import Partida
from simulaciones import simulacion
from bot import decision_bot, calcular_monto_raise
from ui import render_mesa, render_carta
import time


if "estado" not in st.session_state:
    st.session_state["estado"] = "inicio"

# ── BOTÓN VOLVER A INICIO (visible en todos los estados excepto inicio) ──
if st.session_state["estado"] != "inicio":
    with st.sidebar:
        st.markdown("### ⚙️ Opciones")
        if st.button("🏠 Volver a Inicio", use_container_width=True):
            st.session_state.clear()
            st.rerun()
# ── INICIO ──
if st.session_state["estado"] == "inicio":
    st.markdown("""
        <style>
        .main-title { font-size: 45px; font-weight: 800; color: #1E3A8A; margin-bottom: 10px; }
        .subtitle { font-size: 18px; color: #64748B; margin-bottom: 30px; }
        </style>
        <div class="main-title">♠️ Texas Hold'em Simulator</div>
        <div class="subtitle">Desafia a bots en el juego de Poker en su modalidad Texas Hold'em ¿Podrás vencerlos?</div>
    """, unsafe_allow_html=True)

    with st.container():
        col1, col2 = st.columns([1, 1])
        
        with col1:
            nombre = st.text_input("👤 Tu nombre de jugador:", placeholder="Ej. Darth Vader")
            
            # Mapeo de dificultades para el usuario
            opciones_dificultad = {
                "Muy Fácil": 1,
                "Fácil": 2,
                "Normal": 3,
                "Difícil": 4,
                "Experto": 5
            }
            seleccion = st.selectbox("Dificultad de los Bots:", list(opciones_dificultad.keys()), index=2)
            modo_debug = st.checkbox("🐛 Modo Debug (ver cartas y probabilidades de todos)")
            dificultad_elegida = opciones_dificultad[seleccion]

        with col2:
            st.markdown("<br>", unsafe_allow_html=True) # Espaciador
            if st.button("INICIAR PARTIDA", use_container_width=True):
                if not nombre:
                    st.error("Por favor, ingresa un nombre.")
                else:
                    nombres_bots = [
                        "Magnus Carlsen", "Alan Turing", "Steve Jobs", "Friedrich Nietzsche", 
                        "Immanuel Kant", "Aquiles", "Odiseo", "Albert Einstein", "Isaac Newton"
                    ]
                    participantes = random.sample(nombres_bots, 3)
                    participantes.append(nombre)
                    
                    # Asignación de parámetros
                    # Los 3 primeros son bots con la dificultad elegida, el último es el humano (dif 1 por defecto)
                    dificultades = [dificultad_elegida, dificultad_elegida, dificultad_elegida, 1]
                    bots = [True, True, True, False]
                    dineros = [1000] * 4
                    
                    from jugador import crear_jugadores
                    jugadores = crear_jugadores(participantes, dineros, bots, dificultades)
                    random.shuffle(jugadores)
                    
                    st.session_state["partida"] = Partida(jugadores, modo_debug=modo_debug)
                    st.session_state["estado"] = "repartiendo"
                    st.rerun()

# ── REPARTIENDO (transición) ──
elif st.session_state["estado"] == "repartiendo":
    partida = st.session_state["partida"]
    partida.repartir_cartas()
    simulacion(partida.fase, partida.jugadores, partida.baraja, partida.comunitarias)
    partida.cobrar_ciegas()
    partida.iniciar_ronda_apuestas()
    st.session_state["estado"] = "apuestas"
    st.rerun()

# ── APUESTAS ──
elif st.session_state["estado"] == "apuestas":
    partida = st.session_state["partida"]

    # Procesamos decisión pendiente del humano
    if "decision" in st.session_state:
        decision = st.session_state["decision"]
        # Si es raise pero aún no tenemos monto, esperamos
        if decision == "raise" and "monto_raise" not in st.session_state:
            pass
        else:
            st.session_state.pop("decision")
            monto = st.session_state.pop("monto_raise", None)
            partida.avanzar_turno(decision, monto)
            st.rerun()

    # Ronda terminó
    if not partida.ronda_apuestas_activa:
        st.session_state["estado"] = "siguiente_fase"
        st.rerun()

    jugador = partida.turno_jugador

    # Turno del bot — redirigimos a estado intermedio
    if jugador.es_bot:
        st.session_state["estado"] = "turno_bot"
        st.rerun()

    # Turno del humano
    else:
        options = partida.decisiones_posibles(jugador)
        render_mesa(partida, jugador)

        st.markdown("**¿Qué decides?**")
        cols = st.columns(len(options))
        for i, option in enumerate(options):
            with cols[i]:
                if option == "call":
                    label = f"Call ${partida.apuesta_minima - jugador.fase_apuesta}"
                else:
                    label = option.capitalize()
                if st.button(label, key=f"btn_{option}"):
                    st.session_state["decision"] = option
                    st.rerun()

        if st.session_state.get("esperando_raise"):
            max_raise = partida.maximo_raise()
            st.markdown(f"**Monto del raise** — mín: $1 / máx: ${max_raise}")
            monto = st.number_input("Cantidad:", min_value=1, max_value=max_raise, step=1, key="input_raise")
            if st.button("Confirmar raise", key="confirmar_raise"):
                st.session_state["decision"] = "raise"
                st.session_state["monto_raise"] = int(monto)
                st.session_state.pop("esperando_raise")
                st.rerun()
        elif st.session_state.get("decision") == "raise" and "monto_raise" not in st.session_state:
            st.session_state["esperando_raise"] = True
            st.session_state.pop("decision")
            st.rerun()

# ── TURNO BOT: muestra "pensando..." ──
elif st.session_state["estado"] == "turno_bot":
    partida = st.session_state["partida"]
    jugador = partida.turno_jugador
    render_mesa(partida, jugador)
    st.info(f"🤖 Turno de **{jugador.nombre}**...")
    time.sleep(3)
    st.session_state["estado"] = "procesar_bot"
    st.rerun()

# ── PROCESAR BOT: toma decisión y muestra resultado ──
elif st.session_state["estado"] == "procesar_bot":
    partida = st.session_state["partida"]
    jugador = partida.turno_jugador
    options = partida.decisiones_posibles(jugador)

    if options == ["fold", "check"]:
        decision = "check"
        monto = None
    else:
        decision = decision_bot(jugador, partida.jugadores, options)
        monto = calcular_monto_raise(partida.maximo_raise(), jugador.prob_victoria, jugador.dificultad_bot) if decision == "raise" else None

    partida.avanzar_turno(decision, monto)
    render_mesa(partida, jugador)
    st.info(f"🤖 {partida.ultimo_mensaje}")
    time.sleep(3)
    st.session_state["estado"] = "apuestas"
    st.rerun()

# ── SIGUIENTE FASE (transición) ──
elif st.session_state["estado"] == "siguiente_fase":
    partida = st.session_state["partida"]
    jugadores_activos = [j for j in partida.jugadores if j.activo_ronda]

    if len(jugadores_activos) == 1:
        st.session_state["estado"] = "resultado"
        st.rerun()
    elif partida.fase == 3:
        st.session_state["estado"] = "resultado"
        st.rerun()
    else:
        partida.siguiente_fase()
        simulacion(partida.fase, partida.jugadores, partida.baraja, partida.comunitarias)
        partida.iniciar_ronda_apuestas()
        st.session_state["estado"] = "apuestas"
        st.rerun()

# ── RESULTADO ──
elif st.session_state["estado"] == "resultado":
    partida = st.session_state["partida"]
    jugadores_activos = [j for j in partida.jugadores if j.activo_ronda]

    if len(jugadores_activos) == 1:
        ganadores = jugadores_activos
    else:
        partida.calcular_mejores_manos()
        ganadores = partida.determinar_ganador()

    ganancia = partida.repartir_ganancias(ganadores)

    # activar mostrar cartas
    partida.mostrar_cartas_showdown = True

    render_mesa(partida, None)

    for ganador in ganadores:
        st.success(f"🏆 ¡{ganador.nombre} gana el pot de ${ganancia}!")
        if len(jugadores_activos) > 1:
            st.write(f"Mano ganadora: {ganador.mejor_mano_valor[0]}")
            st.markdown(''.join([render_carta(c) for c in ganador.mejor_mano_cartas]), unsafe_allow_html=True)

    if st.button("Siguiente ronda"):
        partida.eliminar_jugadores()
        
        jugador_humano = next(j for j in partida.jugadores if not j.es_bot)
        jugadores_activos = [j for j in partida.jugadores if j.activo_juego]

        if not jugador_humano.activo_juego:
            st.session_state["estado"] = "derrota"
        elif len(jugadores_activos) == 1:
            st.session_state["estado"] = "victoria"
        else:
            partida.reiniciar_ronda()
            st.session_state["estado"] = "repartiendo"
        
        st.rerun()

# ── DERROTA ──
elif st.session_state["estado"] == "derrota":
    st.markdown("""
        <div style='text-align:center; padding:40px;'>
            <div style='font-size:60px;'>😔</div>
            <div style='font-size:36px; font-weight:800; color:#991b1b;'>¡Has perdido!</div>
            <div style='font-size:18px; color:#64748B; margin-top:10px;'>Te quedaste sin fichas. Mejor suerte la próxima vez.</div>
        </div>
    """, unsafe_allow_html=True)
    if st.button("🏠 Volver a Inicio", use_container_width=True):
        st.session_state.clear()
        st.rerun()

# ── VICTORIA ──
elif st.session_state["estado"] == "victoria":
    partida = st.session_state["partida"]
    jugador_humano = next(j for j in partida.jugadores if not j.es_bot)
    st.markdown(f"""
        <div style='text-align:center; padding:40px;'>
            <div style='font-size:60px;'>🏆</div>
            <div style='font-size:36px; font-weight:800; color:#1a7a1a;'>¡Felicidades, {jugador_humano.nombre}!</div>
            <div style='font-size:18px; color:#64748B; margin-top:10px;'>Eliminaste a todos los rivales y ganaste la partida.</div>
        </div>
    """, unsafe_allow_html=True)
    if st.button("🏠 Volver a Inicio", use_container_width=True):
        st.session_state.clear()
        st.rerun()