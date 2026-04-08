
import streamlit as st

def render_carta(carta):
    valor = carta[:-1]
    palo = carta[-1]
    color = "red" if palo in ["♥", "♦"] else "black"
    html = f"<div style='display:inline-block; border:2px solid #ccc; border-radius:8px; width:60px; height:90px; background:white; margin:5px; position:relative; font-family:Arial; box-shadow:2px 2px 4px rgba(0,0,0,0.2);'><div style='position:absolute; top:4px; left:6px; font-size:14px; color:{color}; line-height:1;'>{valor}<br>{palo}</div><div style='position:absolute; top:50%; left:50%; transform:translate(-50%,-50%); font-size:26px; color:{color};'>{palo}</div><div style='position:absolute; bottom:4px; right:6px; font-size:14px; color:{color}; line-height:1; transform:rotate(180deg);'>{valor}<br>{palo}</div></div>"
    return html
    
def render_cartas(cartas):
    html = "<div style='display:flex; flex-wrap:wrap; gap:5px; align-items:center;'>"
    for carta in cartas:
        html += render_carta(carta)
    html += '</div>'
    return html


def render_carta_oculta():
    html = "<div style='display:inline-block; border:2px solid #ccc; border-radius:8px; width:60px; height:90px; background:#8b0000; margin:5px; position:relative; font-family:Arial; box-shadow:2px 2px 4px rgba(0,0,0,0.2); overflow:hidden;'><div style='position:absolute; top:0; left:0; width:100%; height:100%; background-image:repeating-linear-gradient(45deg, rgba(255,255,255,0.08) 0px, rgba(255,255,255,0.08) 4px, transparent 4px, transparent 12px), repeating-linear-gradient(-45deg, rgba(255,255,255,0.08) 0px, rgba(255,255,255,0.08) 4px, transparent 4px, transparent 12px);'></div></div>"
    return html

def obtener_posiciones(partida):
    jugadores = partida.jugadores
    indice_humano = next(i for i, j in enumerate(jugadores) if not j.es_bot)
    reordenados = jugadores[indice_humano:] + jugadores[:indice_humano]
    
    return {
        "abajo": reordenados[0],
        "izquierda": reordenados[1] if len(reordenados) > 1 else None,
        "arriba": reordenados[2] if len(reordenados) > 2 else None,
        "derecha": reordenados[3] if len(reordenados) > 3 else None,
    }


def render_jugador_bot(jugador, partida, activo=True):
    if jugador is None:
        return '<div style="width:150px; height:100px;"></div>'
    
    rol = partida.rol_jugador(jugador)

    if not jugador.activo_juego:
        html = "<div style='text-align:center; padding:8px; opacity:0.4;'>"
        html += f"<div style='font-size:13px; font-weight:bold;'>{jugador.nombre}</div>"
        html += "<div style='font-size:12px; color:#e00; font-weight:bold;'>❌ Eliminado</div>"
        html += "</div>"
        return html

    nombre_str = f"{jugador.nombre} {rol}"
    estado_str = "Fold" if not jugador.activo_ronda else ""

    if partida.mostrar_cartas_showdown and jugador.activo_ronda:
        cartas_html = ''.join([render_carta(c) for c in jugador.cartas])
    elif partida.modo_debug:
        cartas_html = ''.join([render_carta(c) for c in jugador.cartas])
    else:
        cartas_html = render_carta_oculta() + render_carta_oculta()

    prob_html = ""
    if partida.modo_debug and jugador.activo_ronda:
        prob_html = f"<div style='font-size:11px; color:#1a7a1a; font-weight:bold;'>Win: {jugador.prob_victoria:.1%}</div>"

    html = "<div style='text-align:center; padding:8px;'>"
    html += f"<div style='font-size:13px; font-weight:bold;'>{nombre_str}</div>"
    html += f"<div style='font-size:12px; color:#555;'>💰 ${jugador.dinero} | Ap: ${jugador.fase_apuesta}</div>"
    html += f"<div style='font-size:11px; color:#e00;'>{estado_str}</div>"
    html += prob_html
    html += "<div style='display:flex; justify-content:center; margin-top:4px;'>"
    html += cartas_html
    html += "</div></div>"

    return html

def render_mesa(partida, jugador_turno):
    posiciones = obtener_posiciones(partida)
    humano = posiciones["abajo"]

    # ── FILA 1: bot arriba ──
    col_l, col_c, col_r = st.columns([1, 3, 1])
    with col_c:
        bot_arriba = posiciones["arriba"]
        if bot_arriba:
            activo = bot_arriba.activo_juego
            st.markdown(render_jugador_bot(bot_arriba, partida, activo), unsafe_allow_html=True)

    # ── FILA 2: bot izq | mesa | bot der ──
    col_izq, col_mesa, col_der = st.columns([1, 3, 1])

    with col_izq:
        bot_izq = posiciones["izquierda"]
        if bot_izq:
            activo = bot_izq.activo_juego
            st.markdown(render_jugador_bot(bot_izq, partida, activo), unsafe_allow_html=True)

    with col_mesa:
        ultimo = f"{partida.ultimo_raise.nombre}" if partida.ultimo_raise else "Ninguno"
        st.markdown(f'''
        <div style="display:flex; justify-content:center; gap:30px; 
        background:#2d5a27; border-radius:12px; padding:12px; margin-bottom:8px;">
            <div style="text-align:center; color:white;">
                <div style="font-size:11px; opacity:0.8;">FASE</div>
                <div style="font-size:16px; font-weight:bold;">{partida.fase_nombre}</div>
            </div>
            <div style="text-align:center; color:white;">
                <div style="font-size:11px; opacity:0.8;">POT</div>
                <div style="font-size:16px; font-weight:bold;">${partida.pot}</div>
            </div>
            <div style="text-align:center; color:white;">
                <div style="font-size:11px; opacity:0.8;">ÚLTIMO RAISE</div>
                <div style="font-size:16px; font-weight:bold;">{ultimo}</div>
            </div>
        </div>''', unsafe_allow_html=True)

        # Cartas comunitarias
        html_com = '<div style="display:flex; justify-content:center; gap:4px; margin-top:8px;">'
        for carta in partida.comunitarias:
            html_com += render_carta(carta)
        for _ in range(5 - len(partida.comunitarias)):
            html_com += render_carta_oculta()
        html_com += '</div>'
        st.markdown(html_com, unsafe_allow_html=True)

    with col_der:
        bot_der = posiciones["derecha"]
        if bot_der:
            activo = bot_der.activo_juego
            st.markdown(render_jugador_bot(bot_der, partida, activo), unsafe_allow_html=True)

    st.divider()

    # ── FILA 3: jugador humano abajo ──
    col_l, col_c, col_r = st.columns([1, 3, 1])
    with col_c:
        rol = partida.rol_jugador(humano)
        es_tu_turno = jugador_turno == humano
        borde = "2px solid #f0a500" if es_tu_turno else "2px solid #ccc"
        html_cartas = ''.join([render_carta(c) for c in humano.cartas])

        prob_html = ""
        if partida.modo_debug and humano.activo_ronda:
            prob_html = f"<div style='font-size:11px; color:#1a7a1a; font-weight:bold;'>Win: {humano.prob_victoria:.1%}</div>"

        html = f"<div style='text-align:center; padding:10px; border-radius:10px; border:{borde}; background:#fff;'>"
        html += f"<div style='font-size:15px; font-weight:bold;'>⭐ {humano.nombre} {rol}</div>"
        html += f"<div style='font-size:13px; color:#555;'>💰 ${humano.dinero} | Apostado: ${humano.fase_apuesta}</div>"
        html += prob_html
        html += f"<div style='display:flex; justify-content:center; margin-top:6px;'>{html_cartas}</div>"
        html += "</div>"

        st.markdown(html, unsafe_allow_html=True)