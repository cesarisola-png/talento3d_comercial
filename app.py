import streamlit as st
import anthropic
import json
from datetime import date
 
# ── CONFIG ─────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Talento 3D — Análisis DISC Comercial",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="collapsed",
)
 
# ── DATOS ──────────────────────────────────────────────────────────────────
APTS = [
    {"id": "prosp",    "label": "Prospección",             "cat": "Cazador",       "rasgos": ["Automotivación", "Entusiasmo"],
     "desc": "Mide la motivación y dinamismo para la prospección comercial, especialmente por teléfono. Puntuación alta: usa iniciativa para superar obstáculos y suscitar interés. Baja: más sedentario, evita la búsqueda directa."},
    {"id": "enfoque",  "label": "Enfoque cliente",          "cat": "Cazador",       "rasgos": ["Amistoso", "Autoconfianza"],
     "desc": "Disposición natural para aproximarse y atraer el interés de personas a fin de iniciar el intercambio comercial. Alta: habilidades de luchador y sentido de la oportunidad. Baja: dificultad para dirigirse con espontaneidad."},
    {"id": "combat",   "label": "Combatividad",             "cat": "Cazador",       "rasgos": ["Persistencia", "Independencia"],
     "desc": "Perseverancia en la venta y motivación para superar objetivos. Alta: disfruta competir y se recupera ante fracasos. Baja: menor predisposición para competir y superarse."},
    {"id": "red",      "label": "Red de contactos",         "cat": "Desarrollador", "rasgos": ["Amistoso", "Paciencia"],
     "desc": "Facilidad para crear y mantener relaciones duraderas con clientes. Alta: vínculos sólidos, prioriza contactos directivos e influyentes. Baja: relación más formal con clientes."},
    {"id": "satisf",   "label": "Satisfacción del cliente", "cat": "Desarrollador", "rasgos": ["Cooperativismo", "Exactitud"],
     "desc": "Aptitud para garantizar la correcta prestación del servicio y la satisfacción del cliente. Alta: fideliza gracias a su dedicación y sentido del servicio. Baja: se centra menos en la gestión del cliente."},
    {"id": "estrat",   "label": "Ventas estratégicas",      "cat": "Desarrollador", "rasgos": ["Reflexivo", "Sensibilidad"],
     "desc": "Gusto por ventas complejas que se prolongan meses. Alta: gestiona grandes cuentas con múltiples interlocutores. Baja: se inclina por ventas directas y clásicas."},
    {"id": "compnec",  "label": "Comprensión necesidades",  "cat": "Negociador",    "rasgos": ["Reflexivo", "Exactitud"],
     "desc": "Capacidad para identificar las necesidades del cliente y factores decisivos para la venta. Alta: preguntas pertinentes y lectura de indicios. Baja: no logrará leer al cliente de manera eficaz."},
    {"id": "argum",    "label": "Argumentación",            "cat": "Negociador",    "rasgos": ["Autoconfianza", "Entusiasmo"],
     "desc": "Capacidad de mostrar que el producto satisface las necesidades del cliente. Alta: supera objeciones y adapta el discurso. Baja: aprovecha poco su batería de argumentos."},
    {"id": "cierre",   "label": "Finalización / cierre",    "cat": "Negociador",    "rasgos": ["Independencia", "Autoconfianza"],
     "desc": "Capacidad para llevar a cabo la firma manteniendo márgenes. Alta: discute condiciones para un acuerdo óptimo. Baja: no buscará espontáneamente el cierre y puede quedar bloqueado."},
    {"id": "juego",    "label": "Juego comercial",          "cat": "Habilidades",   "rasgos": ["Independencia", "Automotivación"],
     "desc": "Gusto por ventas, negociaciones y ganancias. Alta: proceso de venta como un juego, espontáneo y audaz. Baja: enfoque más cartesiano, lo vive como un deber."},
    {"id": "afirm",    "label": "Afirmación / carisma",     "cat": "Habilidades",   "rasgos": ["Independencia", "Autoconfianza"],
     "desc": "Facultad para hacer valer la presencia e imponer el punto de vista. Alta: seguridad y carisma naturales. Baja: no trata de imponerse o es demasiado consensual."},
    {"id": "autoctrl", "label": "Auto-control",             "cat": "Habilidades",   "rasgos": ["Paciencia", "Exactitud"],
     "desc": "Capacidad para gestionar situaciones difíciles y emociones. Alta: tranquilo y reposado ante fracasos y presión. Baja: reacciona impulsivamente ante adversidades."},
]
 
# Grupos para el selectbox agrupado
PRESET_GRUPOS = {
    "── Genéricos ──": None,
    "Hunter / Cazador":            {"prosp":3,"enfoque":3,"combat":3,"red":1,"satisf":1,"estrat":1,"compnec":2,"argum":3,"cierre":3,"juego":3,"afirm":3,"autoctrl":2},
    "Inside Sales":                {"prosp":3,"enfoque":2,"combat":2,"red":2,"satisf":2,"estrat":1,"compnec":2,"argum":3,"cierre":3,"juego":3,"afirm":2,"autoctrl":2},
    "Consultor Comercial":         {"prosp":1,"enfoque":1,"combat":1,"red":2,"satisf":3,"estrat":3,"compnec":3,"argum":3,"cierre":1,"juego":1,"afirm":2,"autoctrl":3},
    "── Dirección y Gerencia ──": None,
    "Director de Ventas":          {"prosp":2,"enfoque":2,"combat":3,"red":3,"satisf":2,"estrat":3,"compnec":2,"argum":3,"cierre":3,"juego":3,"afirm":3,"autoctrl":3},
    "Gerente de Ventas B2B":       {"prosp":2,"enfoque":2,"combat":3,"red":3,"satisf":2,"estrat":3,"compnec":3,"argum":3,"cierre":3,"juego":3,"afirm":3,"autoctrl":3},
    "Gerente de Negocios (BDM)":   {"prosp":3,"enfoque":3,"combat":3,"red":3,"satisf":2,"estrat":3,"compnec":3,"argum":3,"cierre":2,"juego":3,"afirm":3,"autoctrl":2},
    "── Cuentas Clave ──": None,
    "Key Account Manager (KAM)":   {"prosp":1,"enfoque":2,"combat":2,"red":3,"satisf":3,"estrat":3,"compnec":3,"argum":2,"cierre":2,"juego":2,"afirm":2,"autoctrl":3},
    "Account Manager":             {"prosp":1,"enfoque":2,"combat":2,"red":3,"satisf":3,"estrat":2,"compnec":3,"argum":2,"cierre":2,"juego":2,"afirm":2,"autoctrl":3},
    "Ingeniero Comercial / KAM":   {"prosp":1,"enfoque":2,"combat":2,"red":3,"satisf":3,"estrat":3,"compnec":3,"argum":3,"cierre":2,"juego":2,"afirm":2,"autoctrl":3},
    "── Ejecutivos de Venta ──": None,
    "Ejecutivo de Ventas":         {"prosp":3,"enfoque":3,"combat":3,"red":2,"satisf":2,"estrat":1,"compnec":2,"argum":3,"cierre":3,"juego":3,"afirm":3,"autoctrl":2},
    "Vendedor B2B":                {"prosp":2,"enfoque":2,"combat":3,"red":2,"satisf":2,"estrat":2,"compnec":3,"argum":3,"cierre":3,"juego":3,"afirm":2,"autoctrl":2},
    "Vendedor B2C":                {"prosp":3,"enfoque":3,"combat":2,"red":2,"satisf":2,"estrat":1,"compnec":2,"argum":3,"cierre":3,"juego":3,"afirm":3,"autoctrl":2},
    "Vendedor Técnico-Consultivo": {"prosp":1,"enfoque":2,"combat":2,"red":2,"satisf":3,"estrat":3,"compnec":3,"argum":3,"cierre":2,"juego":2,"afirm":2,"autoctrl":3},
    "Vendedor Asesor":             {"prosp":1,"enfoque":2,"combat":2,"red":3,"satisf":3,"estrat":2,"compnec":3,"argum":3,"cierre":2,"juego":1,"afirm":2,"autoctrl":3},
    "Vendedor Puerta a Puerta":    {"prosp":3,"enfoque":3,"combat":3,"red":1,"satisf":1,"estrat":1,"compnec":2,"argum":3,"cierre":3,"juego":3,"afirm":3,"autoctrl":2},
    "Vendedor Tienda":             {"prosp":1,"enfoque":3,"combat":1,"red":2,"satisf":3,"estrat":1,"compnec":2,"argum":2,"cierre":2,"juego":2,"afirm":2,"autoctrl":3},
    "── Sectores Específicos ──": None,
    "Agente Inmobiliario":         {"prosp":2,"enfoque":3,"combat":2,"red":3,"satisf":3,"estrat":2,"compnec":3,"argum":3,"cierre":3,"juego":2,"afirm":2,"autoctrl":3},
    "Subastador/a":                {"prosp":2,"enfoque":3,"combat":3,"red":2,"satisf":1,"estrat":1,"compnec":1,"argum":3,"cierre":3,"juego":3,"afirm":3,"autoctrl":2},
    "Distribuidor":                {"prosp":2,"enfoque":2,"combat":2,"red":3,"satisf":3,"estrat":2,"compnec":2,"argum":2,"cierre":2,"juego":2,"afirm":1,"autoctrl":3},
    "── Personalizado ──": None,
    "Personalizado":               {"prosp":1,"enfoque":1,"combat":1,"red":1,"satisf":1,"estrat":1,"compnec":1,"argum":1,"cierre":1,"juego":1,"afirm":1,"autoctrl":1},
}
 
PRESETS = {k: v for k, v in PRESET_GRUPOS.items() if v is not None}
 
PATRONES = [
    (lambda d,i,s,c: d>=55 and i>=55 and s>=55 and c<55,  "Perfil valioso (D+I+S)",       "Independencia, autoconfianza y perseverancia"),
    (lambda d,i,s,c: d>=55 and i>=55 and s<55  and c>=55, "Dinámico (D+I+C)",              "Automotivación, entusiasmo y sensibilidad"),
    (lambda d,i,s,c: d>=55 and i<55  and s>=55 and c>=55, "Analista competitivo (D+S+C)",  "Eficiencia, reflexividad y precisión"),
    (lambda d,i,s,c: d<55  and i>=55 and s>=55 and c>=55, "Experto / Profesional (I+S+C)", "Amigable, paciente y cooperativo"),
    (lambda d,i,s,c: d>=55 and i>=55 and s<55  and c<55,  "Competidor (D+I)",              "Automotivación, independencia y entusiasmo"),
    (lambda d,i,s,c: d>=55 and i<55  and s>=55 and c<55,  "Perfil poco común (D+S)",       "Eficiencia, independencia y perseverancia"),
    (lambda d,i,s,c: d>=55 and i<55  and s<55  and c>=55, "Creativo (D+C)",                "Eficiencia, automotivación y precisión"),
    (lambda d,i,s,c: d<55  and i>=55 and s>=55 and c<55,  "Consejero (I+S)",               "Amigable, autoconfianza y paciencia"),
    (lambda d,i,s,c: d<55  and i>=55 and s<55  and c>=55, "Evaluador (I+C)",               "Amigable, entusiasmo y cooperatividad"),
    (lambda d,i,s,c: d<55  and i<55  and s>=55 and c>=55, "Perfeccionista / Técnico (S+C)","Paciencia, reflexividad y cooperatividad"),
    (lambda d,i,s,c: d>=55 and i<55  and s<55  and c<55,  "Entrepreneur / Desarrollador (D)","Eficiencia, independencia y automotivación"),
    (lambda d,i,s,c: d<55  and i>=55 and s<55  and c<55,  "Promotor (I)",                  "Amigable, entusiasmo y autoconfianza"),
    (lambda d,i,s,c: d<55  and i<55  and s>=55 and c<55,  "Planificador / Especialista (S)","Paciencia, reflexividad y perseverancia"),
    (lambda d,i,s,c: d<55  and i<55  and s<55  and c>=55, "Pensador objetivo / Analista (C)","Cooperatividad, precisión y sensibilidad"),
    (lambda d,i,s,c: True,                                 "Perfil equilibrado",            "Sin factor dominante claro"),
]
 
# ── FUNCIONES ──────────────────────────────────────────────────────────────
def rasgo_score(rasgo, D, I, S, C):
    mapa = {
        "Automotivación": D-S, "Independencia": D-C, "Eficiencia": D-I,
        "Entusiasmo": I-S, "Amistoso": I-D, "Autoconfianza": I-C,
        "Paciencia": S-D, "Persistencia": S-C, "Reflexivo": S-I,
        "Exactitud": C-I, "Cooperativismo": C-D, "Sensibilidad": C-S,
    }
    return min(100, max(0, mapa.get(rasgo, 0) + 20))
 
def apt_score(apt, D, I, S, C):
    scores = [rasgo_score(r, D, I, S, C) for r in apt["rasgos"]]
    return round(sum(scores) / len(scores))
 
def detectar_patron(D, I, S, C):
    for fn, nombre, desc in PATRONES:
        if fn(D, I, S, C):
            return nombre, desc
    return "Perfil equilibrado", "Sin factor dominante claro"
 
def rasgos_activos(D, I, S, C, umbral=8):
    todos = [
        ("Automotivación", D-S), ("Independencia", D-C), ("Eficiencia", D-I),
        ("Entusiasmo", I-S), ("Amistoso", I-D), ("Autoconfianza", I-C),
        ("Paciencia", S-D), ("Persistencia", S-C), ("Reflexivo", S-I),
        ("Exactitud", C-I), ("Cooperativismo", C-D), ("Sensibilidad", C-S),
    ]
    return sorted([(l, d) for l, d in todos if d >= umbral], key=lambda x: -x[1])
 
def bar_color(score, req):
    needed = (req / 3) * 100
    if score >= needed: return "#3D9E3D"
    if score >= needed * 0.65: return "#d68910"
    return "#c0392b"
 
def fit_global(results):
    total_w = sum(r["req"] for r in results)
    total_s = sum(r["score"] * r["req"] for r in results)
    return round(total_s / total_w) if total_w > 0 else 0
 
# ── CSS GLOBAL ─────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Barlow:wght@300;400;500;600;700&family=Barlow+Condensed:wght@600;700&display=swap');
 
html, body, [class*="css"] { font-family: 'Barlow', sans-serif !important; }
 
/* Header */
.t3d-header {
    background: #1B2A6B;
    border-radius: 12px;
    padding: 18px 28px;
    display: flex;
    align-items: center;
    gap: 16px;
    margin-bottom: 24px;
}
.t3d-header-text .name {
    font-family: 'Barlow Condensed', sans-serif;
    font-size: 26px;
    font-weight: 700;
    color: #fff;
    letter-spacing: .5px;
    line-height: 1.1;
}
.t3d-header-text .name span { color: #3D9E3D; }
.t3d-header-text .tagline {
    font-size: 10px;
    color: rgba(255,255,255,0.5);
    letter-spacing: .14em;
    text-transform: uppercase;
    margin-top: 3px;
}
.t3d-header-badge {
    margin-left: auto;
    font-size: 11px;
    font-weight: 600;
    letter-spacing: .1em;
    color: rgba(255,255,255,0.45);
    text-transform: uppercase;
}
 
/* Cards */
.t3d-card {
    background: #fff;
    border-radius: 10px;
    padding: 20px 22px;
    border: 1px solid rgba(27,42,107,0.08);
    box-shadow: 0 2px 12px rgba(27,42,107,0.06);
    margin-bottom: 16px;
}
.t3d-card-title {
    font-family: 'Barlow Condensed', sans-serif;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: .14em;
    text-transform: uppercase;
    color: #1B2A6B;
    margin-bottom: 14px;
    display: flex;
    align-items: center;
    gap: 8px;
}
.t3d-step {
    width: 20px; height: 20px;
    border-radius: 50%;
    background: #1B2A6B;
    color: #fff;
    font-size: 10px; font-weight: 700;
    display: inline-flex;
    align-items: center; justify-content: center;
    flex-shrink: 0;
}
.t3d-step-green { background: #3D9E3D; }
 
/* Patron badge */
.patron-badge {
    display: inline-block;
    padding: 4px 14px;
    border-radius: 20px;
    background: #1B2A6B;
    color: #fff;
    font-size: 13px;
    font-weight: 600;
    margin-bottom: 5px;
}
.patron-desc { font-size: 13px; color: #6B6B6B; }
 
/* Rasgo pills */
.rasgo-pill {
    display: inline-block;
    padding: 2px 10px;
    border-radius: 20px;
    font-size: 12px;
    font-weight: 500;
    margin: 2px;
    border: 1px solid;
}
.rasgo-alto   { background:#e8f5e8; color:#1e6b1e; border-color:#3D9E3D; }
.rasgo-medio  { background:#fef6e4; color:#7a5000; border-color:#d68910; }
.rasgo-leve   { background:#f4f4f4; color:#6B6B6B; border-color:#e0e0e0; }
 
/* Métrica */
.metric-box {
    background: #f4f4f4;
    border-radius: 10px;
    padding: 14px 16px;
    text-align: center;
    border: 1px solid #e0e0e0;
}
.metric-val { font-family:'Barlow Condensed',sans-serif; font-size:30px; font-weight:700; }
.metric-lbl { font-size:11px; color:#6B6B6B; text-transform:uppercase; letter-spacing:.08em; }
 
/* Barra */
.bar-wrap { margin-bottom: 9px; }
.bar-label-row { display:flex; align-items:center; justify-content:space-between; margin-bottom:3px; }
.bar-label { font-size:12px; color:#444; }
.bar-req   { font-size:11px; color:#6B6B6B; }
.bar-track { position:relative; height:9px; background:#e0e0e0; border-radius:5px; overflow:visible; }
.bar-fill  { height:9px; border-radius:5px; transition: width .4s; }
.bar-req-line { position:absolute; top:-4px; width:2.5px; height:17px; background:#c0392b; border-radius:2px; z-index:2; }
.bar-num { font-size:12px; font-weight:600; }
 
/* Gap items */
.gap-item { display:flex; gap:9px; margin-bottom:7px; font-size:13px; line-height:1.55; }
.gap-dot  { width:9px; height:9px; border-radius:50%; flex-shrink:0; margin-top:4px; }
.dot-ok   { background:#3D9E3D; }
.dot-warn { background:#d68910; }
.dot-bad  { background:#c0392b; }
 
/* Análisis narrativo */
.analysis-section { background:#fff; border-radius:10px; padding:22px 24px; border:1px solid rgba(27,42,107,0.08); box-shadow:0 2px 12px rgba(27,42,107,0.06); margin-top:16px; }
.analysis-content h3 { font-family:'Barlow Condensed',sans-serif; font-size:19px; font-weight:700; color:#1B2A6B; margin:20px 0 8px; padding-bottom:4px; border-bottom:2px solid #3D9E3D; }
.analysis-content h3:first-child { margin-top:0; }
.analysis-content p  { font-size:14px; line-height:1.75; color:#222; margin-bottom:10px; }
.analysis-content ul, .analysis-content ol { padding-left:18px; margin-bottom:10px; }
.analysis-content li { font-size:14px; line-height:1.7; margin-bottom:4px; }
.analysis-content table { width:100%; border-collapse:collapse; margin:12px 0; font-size:13px; }
.analysis-content th { background:#1B2A6B; color:#fff; padding:8px 12px; text-align:left; font-weight:600; }
.analysis-content td { padding:7px 12px; border-bottom:1px solid #e0e0e0; }
.analysis-content tr:nth-child(even) td { background:#f4f4f4; }
 
/* Cat label */
.cat-label { font-size:11px; font-weight:600; letter-spacing:.1em; text-transform:uppercase; color:#3D9E3D; margin:14px 0 6px; }
 
/* PDF print */
@media print {
    .stButton, .stSlider, .stSelectbox, [data-testid="stSidebar"],
    [data-testid="stVerticalBlock"] > div:first-child,
    header, footer, .t3d-header-badge,
    button, [data-testid="stExpander"] { display:none !important; }
    .t3d-header { background:#1B2A6B !important; -webkit-print-color-adjust:exact; print-color-adjust:exact; }
    body, html, [class*="css"], p, div, span, li, td, th, h1, h2, h3, h4 {
        background:#fff !important;
        color:#111 !important;
        -webkit-print-color-adjust:exact;
        print-color-adjust:exact;
    }
    .t3d-header, .t3d-header * { color:#fff !important; }
    .t3d-header .name span { color:#3D9E3D !important; }
    .patron-badge { background:#1B2A6B !important; color:#fff !important; }
    .rasgo-pill { border:1px solid #ccc !important; }
    .rasgo-alto { background:#e8f5e8 !important; color:#1e6b1e !important; }
    .rasgo-medio { background:#fef6e4 !important; color:#7a5000 !important; }
    .metric-box { background:#f4f4f4 !important; border:1px solid #ccc !important; }
    .bar-track { background:#e0e0e0 !important; }
    .analysis-content h3 { color:#1B2A6B !important; border-color:#3D9E3D !important; }
    .analysis-content table th { background:#1B2A6B !important; color:#fff !important; }
    .analysis-content table td { color:#111 !important; }
    .gap-dot { -webkit-print-color-adjust:exact; print-color-adjust:exact; }
    .dot-ok { background:#3D9E3D !important; }
    .dot-warn { background:#d68910 !important; }
    .dot-bad { background:#c0392b !important; }
    .cat-label { color:#3D9E3D !important; }
    .bar-fill { -webkit-print-color-adjust:exact; print-color-adjust:exact; }
    .bar-req-line { background:#c0392b !important; -webkit-print-color-adjust:exact; }
    .t3d-card { box-shadow:none !important; border:1px solid #ddd !important; }
}
 
/* Quitar padding Streamlit */
.block-container { padding-top: 1.5rem !important; }
div[data-testid="column"] { padding: 0 6px !important; }
</style>
""", unsafe_allow_html=True)
 
# ── HEADER ─────────────────────────────────────────────────────────────────
st.markdown("""
<div class="t3d-header">
  <svg width="48" height="48" viewBox="0 0 60 60" fill="none" xmlns="http://www.w3.org/2000/svg">
    <path d="M34 5.8 A23 23 0 1 1 22 5.8" stroke="#3D9E3D" stroke-width="4.2" stroke-linecap="round"/>
    <path d="M32.5 12.5 A16 16 0 1 1 23.5 12.5" stroke="rgba(255,255,255,0.5)" stroke-width="3.2" stroke-linecap="round"/>
    <path d="M31 19.5 A9 9 0 1 1 25 19.5" stroke="rgba(255,255,255,0.88)" stroke-width="2.4" stroke-linecap="round"/>
    <circle cx="28" cy="24.5" r="4.2" fill="#ffffff"/>
    <path d="M19.5 38 A8.5 8.5 0 0 1 36.5 38" stroke="#ffffff" stroke-width="3.2" stroke-linecap="round" fill="none"/>
  </svg>
  <div class="t3d-header-text">
    <div class="name">TALENTO <span>3D</span></div>
    <div class="tagline">Descubrimos · Diseñamos · Desarrollamos</div>
  </div>
  <div class="t3d-header-badge">Análisis DISC Comercial</div>
</div>
""", unsafe_allow_html=True)
 
# ── DATOS DEL CANDIDATO ────────────────────────────────────────────────────
st.markdown('<div class="t3d-card"><div class="t3d-card-title"><span class="t3d-step t3d-step-green">✦</span>Datos del candidato</div>', unsafe_allow_html=True)
c1, c2, c3 = st.columns(3)
with c1:
    nombre = st.text_input("Nombre del candidato", placeholder="Ej: María González")
with c2:
    empresa = st.text_input("Empresa / Cliente", placeholder="Ej: Acme S.A.")
with c3:
    fecha = st.date_input("Fecha de evaluación", value=date.today())
st.markdown('</div>', unsafe_allow_html=True)
 
# ── COLUMNAS PRINCIPALES ───────────────────────────────────────────────────
col_left, col_right = st.columns([1, 1], gap="medium")
 
# ── COLUMNA IZQUIERDA: PERFIL DEL PUESTO ──────────────────────────────────
with col_left:
    st.markdown('<div class="t3d-card">', unsafe_allow_html=True)
    st.markdown('<div class="t3d-card-title"><span class="t3d-step">1</span>Perfil del puesto</div>', unsafe_allow_html=True)
 
    # Opciones del selectbox: separadores con ── son headers no seleccionables
    opciones = list(PRESET_GRUPOS.keys())
    validas = [o for o in opciones if PRESET_GRUPOS[o] is not None]
    
    preset_sel = st.selectbox(
        "Perfil de puesto",
        opciones,
        index=opciones.index("Hunter / Cazador"),
        key="preset",
        format_func=lambda x: x
    )
    # Si eligió un separador, usar el siguiente válido
    if PRESET_GRUPOS.get(preset_sel) is None:
        preset_sel = validas[0]
 
    if "reqs" not in st.session_state or st.session_state.get("last_preset") != preset_sel:
        st.session_state.reqs = dict(PRESETS[preset_sel])
        st.session_state.last_preset = preset_sel
 
    reqs = st.session_state.reqs
 
    st.markdown("**Importancia por aptitud** (1 = útil · 2 = importante · 3 = crítica)", unsafe_allow_html=False)
 
    cats = {}
    for a in APTS:
        cats.setdefault(a["cat"], []).append(a)
 
    for cat, apts in cats.items():
        st.markdown(f'<div class="cat-label">{cat}</div>', unsafe_allow_html=True)
        for a in apts:
            col_n, col_s = st.columns([3, 2])
            with col_n:
                st.markdown(f'<span style="font-size:13px">{a["label"]}</span>', unsafe_allow_html=True)
                with st.expander("ℹ️ ver descripción", expanded=False):
                    st.caption(a["desc"])
            with col_s:
                val = st.select_slider(
                    label=a["label"],
                    options=[0, 1, 2, 3],
                    value=reqs.get(a["id"], 1),
                    key=f"req_{a['id']}",
                    label_visibility="collapsed",
                    format_func=lambda x: ["—", "★☆☆", "★★☆", "★★★"][x]
                )
                st.session_state.reqs[a["id"]] = val
 
    st.markdown('</div>', unsafe_allow_html=True)
 
# ── COLUMNA DERECHA: DISC + PATRÓN ────────────────────────────────────────
with col_right:
    st.markdown('<div class="t3d-card">', unsafe_allow_html=True)
    st.markdown('<div class="t3d-card-title"><span class="t3d-step">2</span>Valores DISC del candidato</div>', unsafe_allow_html=True)
 
    D = st.slider("D — Dominancia",   0, 100, 60, key="sD")
    I = st.slider("I — Influencia",   0, 100, 55, key="sI")
    S = st.slider("S — Estabilidad",  0, 100, 40, key="sS")
    C = st.slider("C — Concienzudez", 0, 100, 45, key="sC")
 
    st.divider()
    st.markdown('<div class="t3d-card-title" style="margin-bottom:8px">Patrón detectado</div>', unsafe_allow_html=True)
    patron_n, patron_d = detectar_patron(D, I, S, C)
    st.markdown(f'<div class="patron-badge">{patron_n}</div><div class="patron-desc">{patron_d}</div>', unsafe_allow_html=True)
 
    activos = rasgos_activos(D, I, S, C)
    if activos:
        pills = ""
        for label, diff in activos:
            nivel = "alto" if diff >= 35 else "medio" if diff >= 15 else "leve"
            dot = "●" if nivel == "alto" else "◑" if nivel == "medio" else "○"
            pills += f'<span class="rasgo-pill rasgo-{nivel}">{dot} {label}</span>'
        st.markdown(f'<div style="margin-top:10px;line-height:2.2">{pills}</div>', unsafe_allow_html=True)
 
    st.markdown('</div>', unsafe_allow_html=True)
 
# ── CALCULAR RESULTADOS ────────────────────────────────────────────────────
reqs_actual = {a["id"]: st.session_state.reqs.get(a["id"], 1) for a in APTS}
results = [{"a": a, "score": apt_score(a, D, I, S, C), "req": reqs_actual[a["id"]]} for a in APTS]
fit_pct = fit_global(results)
fortalezas = [r for r in results if r["req"] >= 2 and r["score"] >= 65]
brechas    = [r for r in results if r["req"] >= 2 and r["score"] < 45]
 
# ── RESULTADO ──────────────────────────────────────────────────────────────
st.markdown('<div class="t3d-card">', unsafe_allow_html=True)
st.markdown('<div class="t3d-card-title"><span class="t3d-step t3d-step-green">3</span>Resultado del análisis</div>', unsafe_allow_html=True)
 
# Encabezado candidato
if nombre or empresa:
    info = f"**{nombre}**" if nombre else ""
    if empresa: info += f"  ·  {empresa}"
    info += f"  ·  {fecha.strftime('%d/%m/%Y')}"
    st.markdown(info)
    st.divider()
 
# Métricas
fit_color = "#3D9E3D" if fit_pct >= 65 else "#d68910" if fit_pct >= 45 else "#c0392b"
brec_color = "#c0392b" if len(brechas) > 2 else "#d68910" if len(brechas) > 0 else "#3D9E3D"
 
mc1, mc2, mc3 = st.columns(3)
with mc1:
    st.markdown(f'<div class="metric-box"><div class="metric-val" style="color:{fit_color}">{fit_pct}%</div><div class="metric-lbl">Fit global</div></div>', unsafe_allow_html=True)
with mc2:
    st.markdown(f'<div class="metric-box"><div class="metric-val" style="color:#3D9E3D">{len(fortalezas)}</div><div class="metric-lbl">Fortalezas clave</div></div>', unsafe_allow_html=True)
with mc3:
    st.markdown(f'<div class="metric-box"><div class="metric-val" style="color:{brec_color}">{len(brechas)}</div><div class="metric-lbl">Brechas críticas</div></div>', unsafe_allow_html=True)
 
st.markdown("<br>", unsafe_allow_html=True)
 
# Barras por categoría
last_cat = ""
bars_html = ""
for r in results:
    a, score, req = r["a"], r["score"], r["req"]
    if a["cat"] != last_cat:
        bars_html += f'<div class="cat-label">{a["cat"]}</div>'
        last_cat = a["cat"]
    req_pct = round((req / 3) * 100)
    color = bar_color(score, req)
    stars = "★" * req + "☆" * (3 - req)
    bars_html += f"""
    <div class="bar-wrap">
      <div class="bar-label-row">
        <span class="bar-label">{a['label']} <span style="color:#3D9E3D;font-size:10px">{stars}</span></span>
        <span class="bar-num" style="color:{color}">{score}</span>
      </div>
      <div class="bar-track">
        <div class="bar-fill" style="width:{score}%;background:{color}"></div>
        <div class="bar-req-line" style="left:calc({req_pct}% - 1px)"></div>
      </div>
    </div>"""
 
bars_html += '<div style="font-size:11px;color:#6B6B6B;margin-top:8px">🔴 Línea roja = requerimiento del puesto &nbsp;·&nbsp; 🟢 Verde = supera &nbsp;·&nbsp; 🟡 Amarillo = potencial &nbsp;·&nbsp; 🔴 Rojo = brecha</div>'
st.markdown(bars_html, unsafe_allow_html=True)
 
st.divider()
 
# Análisis de brechas
fort_list = sorted([r for r in results if r["req"] >= 2 and r["score"] >= 65], key=lambda x: -x["score"])
warn_list = [r for r in results if r["req"] >= 2 and r["score"] >= 45 and r["score"] < 65]
brec_list = sorted([r for r in results if r["req"] >= 2 and r["score"] < 45], key=lambda x: x["score"])
 
gaps_html = ""
if fort_list:
    gaps_html += '<div style="font-size:11px;font-weight:700;color:#1e6b1e;text-transform:uppercase;letter-spacing:.08em;margin-bottom:6px">Fortalezas naturales</div>'
    for r in fort_list:
        gaps_html += f'<div class="gap-item"><div class="gap-dot dot-ok"></div><div><strong>{r["a"]["label"]}</strong> ({r["score"]}/100) — Rendirá sin esfuerzo. Potenciar desde el primer día.</div></div>'
if warn_list:
    gaps_html += '<div style="font-size:11px;font-weight:700;color:#7a5000;text-transform:uppercase;letter-spacing:.08em;margin:12px 0 6px">Potencial con desarrollo</div>'
    for r in warn_list:
        gaps_html += f'<div class="gap-item"><div class="gap-dot dot-warn"></div><div><strong>{r["a"]["label"]}</strong> ({r["score"]}/100) — Alcanzable con entrenamiento o metodología estructurada.</div></div>'
if brec_list:
    gaps_html += '<div style="font-size:11px;font-weight:700;color:#7a1a1a;text-transform:uppercase;letter-spacing:.08em;margin:12px 0 6px">Brechas críticas</div>'
    for r in brec_list:
        gaps_html += f'<div class="gap-item"><div class="gap-dot dot-bad"></div><div><strong>{r["a"]["label"]}</strong> ({r["score"]}/100) — Requiere compensación, acompañamiento intensivo o rediseño del rol.</div></div>'
if not gaps_html:
    gaps_html = '<span style="font-size:13px;color:#6B6B6B">Aumentá la importancia (★) de las aptitudes para ver el análisis de brechas.</span>'
 
st.markdown(gaps_html, unsafe_allow_html=True)
st.markdown('</div>', unsafe_allow_html=True)
 
# ── ANÁLISIS NARRATIVO IA ──────────────────────────────────────────────────
st.markdown("---")
st.markdown('<div class="t3d-card-title" style="font-size:14px;margin-bottom:16px"><span class="t3d-step" style="background:#7B61FF">✦</span>Análisis narrativo completo — IA</div>', unsafe_allow_html=True)
 
if st.button("🧠 Generar análisis narrativo", type="primary", use_container_width=False):
    try:
        client = anthropic.Anthropic(api_key=st.secrets["ANTHROPIC_API_KEY"])
    except Exception:
        st.error("No se encontró la API key. Configurala en los secrets de Streamlit Cloud como ANTHROPIC_API_KEY.")
        st.stop()
 
    apt_list_str = "\n".join([
        f"- {r['a']['label']}: score {r['score']}/100, requerimiento {r['req']}/3"
        for r in results
    ])
    activos_str = ", ".join([l for l, d in rasgos_activos(D, I, S, C)]) or "Sin rasgos dominantes claros"
    fecha_str = fecha.strftime("%d/%m/%Y")
 
    prompt = f"""Sos un consultor experto en selección comercial usando metodología DISC.
Realizá un análisis narrativo completo y profesional en español del siguiente candidato para el puesto indicado.
 
CANDIDATO: {nombre or 'Sin nombre'}{' — ' + empresa if empresa else ''} — {fecha_str}
PERFIL DISC: D={D}, I={I}, S={S}, C={C}
PATRÓN CLÁSICO: {patron_n} — {patron_d}
RASGOS DOMINANTES: {activos_str}
PUESTO: {preset_sel}
FIT GLOBAL CALCULADO: {fit_pct}%
 
APTITUDES (score candidato / requerimiento del puesto):
{apt_list_str}
 
Escribí el análisis en formato Markdown con estas cuatro secciones con ## :
## Lectura del perfil
## Análisis por competencia
## Recomendación de contratación
## Sugerencias de onboarding
 
El análisis debe ser concreto, profundo y accionable. Usá negrita para conceptos clave.
En "Análisis por competencia" comentá cada aptitud con requerimiento 2/3 o 3/3.
En "Recomendación" incluí una tabla markdown con dimensiones, exigencia y fit.
En "Onboarding" dá pasos concretos para las primeras semanas."""
 
    with st.spinner("Generando análisis con IA..."):
        response = client.messages.create(
            model="claude-sonnet-4-5",
            max_tokens=2500,
            messages=[{"role": "user", "content": prompt}]
        )
        analysis_text = response.content[0].text
        st.session_state.analysis = analysis_text
 
if "analysis" in st.session_state:
    st.markdown('<div class="analysis-content">', unsafe_allow_html=True)
    st.markdown(st.session_state.analysis)
    st.markdown('</div>', unsafe_allow_html=True)
 
    st.markdown("---")
    st.components.v1.html("""
    <button onclick="window.parent.print()" style="
        background:#1B2A6B;color:#fff;border:none;border-radius:8px;
        padding:10px 22px;font-size:13px;font-weight:600;cursor:pointer;
        font-family:sans-serif;letter-spacing:.03em;">
        🖨️ Imprimir / Guardar PDF
    </button>
    """, height=50)
 
# ── FOOTER ─────────────────────────────────────────────────────────────────
st.markdown("""
<div style="text-align:center;padding:24px 0 8px;font-size:12px;color:#aaa;letter-spacing:.04em">
  © 2025 <span style="color:#3D9E3D;font-weight:600">Talento 3D</span> · Descubrimos · Diseñamos · Desarrollamos
</div>
""", unsafe_allow_html=True)
