import math
import os

import joblib
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="Predicción de abandono de clientes",
    page_icon="📶",
    layout="wide",
    initial_sidebar_state="collapsed",
)

BASE = os.path.dirname(os.path.abspath(__file__))

INK, TEAL, MUTED, LINE = "#0F2438", "#0B7A75", "#5B6B7B", "#E2E8EE"
BLUE, VIOLET, AMBER, CORAL, GREEN = "#2F6FDE", "#6D5BD0", "#E2A21F", "#E0594F", "#2E8B6A"
# (color principal, color de texto) por fase
FASE_COL = {1: (BLUE, "#1F55B5"), 2: (TEAL, "#0B5F5B"), 3: (VIOLET, "#5443B0"),
            4: (AMBER, "#8A5E0B"), 5: (CORAL, "#B03C32"), 6: (GREEN, "#1F6B50")}
LOW, MID, HIGH = "#2E8B6A", "#D99A1E", "#C8443B"

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&display=swap');
html, body, [class*="css"], .stApp, button, input, select, textarea {
  font-family: 'Manrope', 'Segoe UI', system-ui, sans-serif !important;
}
.stApp {background: #EAF0F6;}
#MainMenu, footer, header[data-testid="stHeader"] {display: none !important;}
section[data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"], [data-testid="collapsedControl"] {display: none !important;}
.block-container, [data-testid="stMainBlockContainer"] {max-width: 100% !important; padding: 1.2rem 4vw 3rem 4vw !important;}

/* ---------- barra de navegación ---------- */
.st-key-navbar {background: #fff; border: 1px solid #DCE4EC; border-top: 4px solid #0B7A75; border-radius: 16px; padding: 6px 20px; margin-bottom: 26px;}
.brand {display: flex; align-items: center; gap: 10px; font-weight: 800; font-size: 1.15rem; color: #0F2438; letter-spacing: -0.01em; white-space: nowrap;}
.brand-bars {display: flex; gap: 3px; align-items: flex-end; height: 24px;}
.brand-bars span {width: 5px; border-radius: 2px; display: block;}
.st-key-navbar div.stButton > button {border: none; background: transparent; box-shadow: none; padding: 0.55rem 0.4rem; border-radius: 10px;}
.st-key-navbar div.stButton > button p {color: #5B6B7B; font-weight: 600; font-size: .93rem;}
.st-key-navbar div.stButton > button:hover {background: #EEF3F7; color: #0B7A75;}
.st-key-navbar div.stButton > button:hover p {color: #0B7A75;}
.st-key-navbar div.stButton > button[kind="primary"], .st-key-navbar div.stButton > button[data-testid="stBaseButton-primary"] {background: #0B7A75; padding: 0.55rem 0.4rem;}
.st-key-navbar div.stButton > button[kind="primary"] p, .st-key-navbar div.stButton > button[data-testid="stBaseButton-primary"] p {color: #fff;}

/* ---------- portada ---------- */
.hero {background: #0B7A75; color: #fff; border-radius: 22px; padding: 56px 60px;
  display: flex; flex-wrap: wrap; gap: 32px; align-items: flex-end; justify-content: space-between;}
.hero-title {font-size: 3rem; line-height: 1.07; font-weight: 800; letter-spacing: -0.025em; max-width: 680px;}
.hero-text {margin-top: 18px; color: #D7F0EE; font-size: 1.1rem; line-height: 1.6; max-width: 600px;}
.bars {display: flex; gap: 12px; align-items: flex-end; height: 160px;}
.bars span {width: 26px; border-radius: 7px; display: block;}

/* ---------- títulos ---------- */
.page-title {font-size: 2.1rem; font-weight: 800; letter-spacing: -0.02em; color: #0F2438; margin: 0;}
.fase {display: inline-block; padding: 4px 14px; border-radius: 999px; font-size: .8rem; font-weight: 700;
  margin-left: 14px; vertical-align: middle; letter-spacing: 0;}
.page-sub {color: #4A5B6C; font-size: 1.05rem; margin: 8px 0 26px 0; max-width: 760px; line-height: 1.5;}
.section-title {font-size: 1.3rem; font-weight: 800; color: #0F2438; margin: 38px 0 16px 0; letter-spacing: -0.01em;
  display: flex; align-items: center; gap: 10px;}
.section-title::before {content: ""; width: 6px; height: 22px; border-radius: 3px; background: #0B7A75; display: block;}

/* ---------- tarjetas ---------- */
.card {background: #fff; border: 1px solid #DCE4EC; border-radius: 14px; padding: 20px 22px; height: 100%;}
.card-title {font-weight: 700; color: #0F2438; margin-bottom: 6px; font-size: 1.03rem;}
.card p {color: #3B4C5C; line-height: 1.55; font-size: .96rem; margin: 0;}
.kpi {background: #fff; border: 1px solid #DCE4EC; border-top: 5px solid #0B7A75; border-radius: 14px; padding: 18px 20px; height: 100%;}
.kpi-v {font-size: 2.1rem; font-weight: 800; letter-spacing: -0.02em; line-height: 1.1;}
.kpi-l {color: #4A5B6C; font-size: .9rem; margin-top: 4px;}
.step {display: flex; gap: 14px; align-items: flex-start;}
.step-n {flex: 0 0 36px; height: 36px; border-radius: 50%; font-weight: 800; display: flex; align-items: center; justify-content: center;}
.note {border-left: 5px solid #0B7A75; background: #E3F2F1; border-radius: 6px 14px 14px 6px;
  padding: 14px 18px; color: #1F3B3A; line-height: 1.55;}
.note.warn {border-left-color: #E2A21F; background: #FBF3DF; color: #5C4310;}
.pill {display: inline-block; padding: 4px 14px; border-radius: 999px; font-size: .85rem; font-weight: 700;}
.chip {display: inline-block; padding: 4px 10px; border-radius: 8px; background: #E3F2F1; color: #0B5F5B;
  font-size: .82rem; font-weight: 600; margin: 3px 4px 0 0;}

/* ---------- gráficos ---------- */
.mrow {margin-bottom: 20px;}
.mrow-top {display: flex; justify-content: space-between; font-weight: 600; color: #0F2438; font-size: .95rem;}
.bar-wrap {position: relative; height: 14px; background: #E1E8EF; border-radius: 999px; margin-top: 8px;}
.bar-fill {height: 14px; border-radius: 999px;}
.bar-target {position: absolute; top: -5px; width: 3px; height: 24px; background: #0F2438; border-radius: 2px;}
.cm {display: grid; grid-template-columns: 120px 1fr 1fr; gap: 8px; align-items: stretch;}
.cm-h {text-align: center; color: #5B6B7B; font-size: .82rem; font-weight: 600; padding-bottom: 2px;}
.cm-v {color: #5B6B7B; font-size: .82rem; font-weight: 600; display: flex; align-items: center;}
.cm-c {border-radius: 12px; padding: 20px 10px; text-align: center; font-size: 2rem; font-weight: 800;}
.cm-c small {display: block; font-size: .78rem; font-weight: 600; margin-top: 4px;}
.cm-ok {background: #0B7A75; color: #fff;}
.cm-fp {background: #F9E6B8; color: #7A5209;}
.cm-fn {background: #F8D5D1; color: #9C2F27;}

/* ---------- resultado ---------- */
.result {background: #fff; border: 1px solid #DCE4EC; border-radius: 18px; padding: 24px; text-align: center;}
.reco {border-radius: 14px; padding: 14px 16px; text-align: left; margin-top: 12px; line-height: 1.5; font-size: .96rem;}

/* ---------- tablas y botones ---------- */
[data-testid="stTable"] table {border: 1px solid #DCE4EC; border-radius: 12px; border-collapse: separate;
  border-spacing: 0; overflow: hidden; width: 100%; background: #fff;}
[data-testid="stTable"] th, [data-testid="stTable"] td {padding: 11px 16px; border-bottom: 1px solid #EEF2F6; font-size: .95rem;}
[data-testid="stTable"] thead th {background: #0F2438; color: #fff; font-weight: 700;}
[data-testid="stTable"] tbody th {font-weight: 700; color: #0F2438; text-align: left; background: #F4F8FB;}
div.stButton > button {border-radius: 10px; font-weight: 600; border: 1px solid #C3CFDB; background: #fff;}
div.stButton > button:hover {border-color: #0B7A75; color: #0B7A75;}
div.stButton > button[kind="primary"] {background: #0B7A75; border-color: #0B7A75; color: #fff; padding: 0.5rem 1.4rem;}
div.stButton > button[kind="primary"]:hover {background: #095F5B; border-color: #095F5B; color: #fff;}
.footer {margin-top: 48px; padding: 18px 22px; background: #0F2438; color: #AFC0CF; font-size: .86rem; border-radius: 14px;
  display: flex; justify-content: space-between; flex-wrap: wrap; gap: 8px;}
</style>
"""


def html(s):
    st.markdown("\n".join(line.strip() for line in s.splitlines() if line.strip()), unsafe_allow_html=True)


def encabezado(titulo, sub, fase=None):
    pill = ""
    if fase:
        c, t = FASE_COL[fase]
        pill = f'<span class="fase" style="background:{c}22;color:{t}">Fase {fase}</span>'
    html(f'<div class="page-title">{titulo}{pill}</div><div class="page-sub">{sub}</div>')


def subtitulo(texto):
    html(f'<div class="section-title">{texto}</div>')


def tabla(df):
    st.table(df.set_index(df.columns[0]))


def nota(texto, tipo=""):
    html(f'<div class="note {tipo}">{texto}</div>')


def tarjeta(titulo, texto, color=None):
    borde = f' style="border-top:5px solid {color}"' if color else ""
    html(f'<div class="card"{borde}><div class="card-title">{titulo}</div><p>{texto}</p></div>')


def kpi(valor, etiqueta, color=TEAL):
    html(f'<div class="kpi" style="border-top-color:{color}"><div class="kpi-v" style="color:{color}">{valor}</div>'
         f'<div class="kpi-l">{etiqueta}</div></div>')


def metrica(nombre, valor, objetivo=None, color=TEAL):
    marca = f'<div class="bar-target" style="left:{objetivo * 100:.0f}%"></div>' if objetivo else ""
    html(f'<div class="mrow"><div class="mrow-top"><span>{nombre}</span><span>{valor:.0%}</span></div>'
         f'<div class="bar-wrap"><div class="bar-fill" style="width:{valor * 100:.0f}%;background:{color}"></div>{marca}</div></div>')


def ir_a(nombre):
    st.session_state["nav"] = nombre


@st.cache_resource
def cargar_modelo():
    return joblib.load(os.path.join(BASE, "modelo.joblib"))


def gauge(prob, color):
    largo = math.pi * 80
    marcas = ""
    for f in (0.40, 0.70):
        a = math.pi * (1 - f)
        x1, y1 = 100 + 68 * math.cos(a), 100 - 68 * math.sin(a)
        x2, y2 = 100 + 92 * math.cos(a), 100 - 92 * math.sin(a)
        marcas += f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{INK}" stroke-width="2"/>'
    return (
        '<svg viewBox="0 0 200 125" width="100%" style="max-width:300px">'
        f'<path d="M20 100 A80 80 0 0 1 180 100" fill="none" stroke="{LINE}" stroke-width="16" stroke-linecap="round"/>'
        f'<path d="M20 100 A80 80 0 0 1 180 100" fill="none" stroke="{color}" stroke-width="16" '
        f'stroke-linecap="round" stroke-dasharray="{prob * largo:.1f} {largo:.1f}"/>'
        f'{marcas}'
        f'<text x="100" y="92" text-anchor="middle" font-size="34" font-weight="800" fill="{INK}">{prob:.0%}</text>'
        f'<text x="100" y="114" text-anchor="middle" font-size="10.5" fill="{MUTED}">probabilidad de abandono</text>'
        '</svg>'
    )


st.markdown(CSS, unsafe_allow_html=True)

SECCIONES = ["Inicio", "Problema y datos", "Preparación", "Modelo", "Evaluación", "Probar el modelo", "Monitoreo"]
st.session_state.setdefault("nav", "Inicio")

with st.container(key="navbar"):
    cols = st.columns([2.2] + [1.4] * len(SECCIONES), vertical_alignment="center")
    with cols[0]:
        html('<div class="brand"><div class="brand-bars"><span style="height:35%;background:#0B7A75"></span>'
             '<span style="height:55%;background:#0B7A75"></span><span style="height:75%;background:#E2A21F"></span>'
             '<span style="height:100%;background:#E0594F"></span></div>Churn Telco</div>')
    for col, nombre in zip(cols[1:], SECCIONES):
        with col:
            st.button(
                nombre,
                key=f"nav_{nombre}",
                type="primary" if st.session_state["nav"] == nombre else "secondary",
                on_click=ir_a,
                args=(nombre,),
                use_container_width=True,
            )
seccion = st.session_state["nav"]

# ------------------------------------------------------------------ INICIO
if seccion == "Inicio":
    html("""
    <div class="hero">
      <div>
        <div class="hero-title">Predicción de abandono de clientes</div>
        <div class="hero-text">Ayuda a decidir a qué clientes de una empresa de telecomunicaciones ofrecer un descuento para que no abandonen el servicio.</div>
      </div>
      <div class="bars">
        <span style="height:28%;background:#FFFFFF"></span><span style="height:46%;background:#FFFFFF"></span>
        <span style="height:64%;background:#FFFFFF"></span><span style="height:82%;background:#F5C451"></span>
        <span style="height:100%;background:#FF8A7A"></span>
      </div>
    </div>
    """)
    st.write("")
    st.button("Probar el modelo", type="primary", on_click=ir_a, args=("Probar el modelo",))
    st.write("")
    k = st.columns(4)
    with k[0]:
        kpi("7.043", "clientes analizados", BLUE)
    with k[1]:
        kpi("21", "variables por cliente", VIOLET)
    with k[2]:
        kpi("77 %", "de los abandonos detectados", TEAL)
    with k[3]:
        kpi("3", "niveles de riesgo con acción sugerida", CORAL)

    subtitulo("Cómo funciona")
    p = st.columns(3)
    pasos = [
        ("1", "Ingresa los datos", "Contrato, servicios, antigüedad y cobros del cliente."),
        ("2", "El modelo calcula", "Estima la probabilidad de que el cliente abandone."),
        ("3", "Recibe una recomendación", "Retener con descuento, ofrecer algo ligero o no hacer nada."),
    ]
    for col, (n, t, d), cn in zip(p, pasos, [BLUE, VIOLET, CORAL]):
        with col:
            html(f'<div class="card"><div class="step"><div class="step-n" style="background:{cn}22;color:{cn}">{n}</div>'
                 f'<div><div class="card-title">{t}</div><p>{d}</p></div></div></div>')

    subtitulo("Recorrido del proyecto")
    st.caption("Seguimos las fases de CRISP-ML(Q). Usa la barra superior para recorrerlas.")
    fases = [
        ("Problema y datos", "La decisión de negocio, el criterio de éxito y el origen del dataset."),
        ("Preparación", "Limpieza, codificación y división de los datos."),
        ("Modelo", "Random Forest dentro de un pipeline reproducible."),
        ("Evaluación", "Recall de 77 % frente al 70 % esperado."),
        ("Probar el modelo", "Ingresa un cliente y recibe una recomendación."),
        ("Monitoreo", "Cuándo reentrenar y qué riesgos vigilar."),
    ]
    for i in range(0, 6, 3):
        cols = st.columns(3)
        for col, j in zip(cols, range(i, i + 3)):
            t, d = fases[j]
            with col:
                tarjeta(f"Fase {j + 1}. {t}", d, FASE_COL[j + 1][0])
        st.write("")

    subtitulo("Integrantes")
    nombres = ["Jean Stalin Huamani Huayhua", "Alexander Choquehuanca Perez", "Elvis Andres Patana Chavez",
               "Jose Manuel Catari Apaza", "Sebastian Rodrigo Vera Soria"]
    cols_int = st.columns(5)
    for col, nom in zip(cols_int, nombres):
        with col:
            html(f'<div class="card"><div class="card-title">{nom}</div></div>')

# --------------------------------------------------------- PROBLEMA Y DATOS
elif seccion == "Problema y datos":
    encabezado("Problema y datos", "Qué decisión se quiere apoyar y con qué información.", 1)
    c1, c2 = st.columns(2)
    with c1:
        tarjeta("Decisión de negocio", "¿A qué clientes ofrecer un descuento a cambio de un contrato anual para evitar que abandonen el servicio?", BLUE)
    with c2:
        tarjeta("Criterio de éxito", "Recall de al menos 70 % en la clase «abandona» sobre los datos de prueba. Lo costoso es no detectar a un cliente que se va.", TEAL)
    st.write("")
    tarjeta("Origen del dataset", "Telco Customer Churn, Kaggle (blastchar), IBM Sample Data. 7.043 clientes y 21 columnas. "
            "kaggle.com/datasets/blastchar/telco-customer-churn", VIOLET)
    subtitulo("Verificación del dataset")
    tabla(pd.DataFrame({
        "Control": ["Tamaño", "Valores nulos", "Tipos de dato", "Variable objetivo"],
        "Resultado": [
            "7.043 filas y 21 columnas",
            "0 aparentes; 11 filas con TotalCharges en blanco",
            "18 de texto, 2 enteras y 1 decimal (TotalCharges venía como texto)",
            "Churn: 73,5 % No y 26,5 % Yes (desbalance moderado)",
        ],
    }))
    st.write("")
    with st.expander("Las 21 variables del dataset", expanded=True):
        tabla(pd.DataFrame({
            "Variable": ["customerID", "gender", "SeniorCitizen", "Partner", "Dependents", "tenure",
                         "PhoneService", "MultipleLines", "InternetService", "OnlineSecurity",
                         "OnlineBackup", "DeviceProtection", "TechSupport", "StreamingTV",
                         "StreamingMovies", "Contract", "PaperlessBilling", "PaymentMethod",
                         "MonthlyCharges", "TotalCharges", "Churn"],
            "Significado": ["Identificador (no sirve para predecir)", "Género", "Adulto mayor (0/1)",
                            "Tiene pareja", "Tiene personas a cargo", "Meses como cliente",
                            "Servicio telefónico", "Varias líneas", "Tipo de internet",
                            "Seguridad en línea", "Respaldo en línea", "Protección de dispositivos",
                            "Soporte técnico", "TV en streaming", "Películas en streaming",
                            "Tipo de contrato", "Factura electrónica", "Método de pago",
                            "Cobro mensual", "Total cobrado hasta hoy", "Variable objetivo: abandonó (Yes/No)"],
        }))
    st.write("")
    nota("<b>Control de calidad.</b> El dataset contiene la información necesaria para la decisión y la variable objetivo está definida.")

# -------------------------------------------------------------- PREPARACIÓN
elif seccion == "Preparación":
    encabezado("Preparación de los datos", "Cada paso con su justificación.", 2)
    k = st.columns(3)
    with k[0]:
        kpi("5.634", "clientes de entrenamiento (80 %)", TEAL)
    with k[1]:
        kpi("1.409", "clientes de prueba (20 %)", AMBER)
    with k[2]:
        kpi("26,5 %", "de abandono en ambos conjuntos", CORAL)
    st.write("")
    tabla(pd.DataFrame({
        "Paso": [
            "TotalCharges a número; 11 vacíos en 0",
            "Eliminar customerID",
            "Codificar Churn como 0/1",
            "One-Hot en variables categóricas",
            "Escalar variables numéricas",
            "División 80/20 estratificada",
        ],
        "Justificación": [
            "Son clientes nuevos con tenure = 0, sin cobros acumulados",
            "Es un identificador, no aporta a la predicción",
            "El modelo necesita un objetivo numérico",
            "Los algoritmos no leen texto",
            "Evita que TotalCharges pese más por su magnitud",
            "Mantiene la proporción de abandono (26,5 %) en ambos conjuntos",
        ],
    }))
    st.write("")
    nota("<b>Control de calidad.</b> No quedan nulos, Churn no está entre las variables de entrada y el preprocesamiento se ajusta solo con datos de entrenamiento, dentro del pipeline.")

# ------------------------------------------------------------------- MODELO
elif seccion == "Modelo":
    encabezado("Modelo", "Aprendizaje supervisado: clasificación con Random Forest.", 3)
    tarjeta("Por qué Random Forest", "Maneja variables numéricas y categóricas, captura relaciones no lineales y entrega probabilidades, que es lo que la decisión necesita.", VIOLET)
    subtitulo("Parámetros")
    tabla(pd.DataFrame({
        "Parámetro": ["n_estimators", "max_depth", "class_weight", "random_state"],
        "Valor y motivo": [
            "200 árboles",
            "8, limita el sobreajuste",
            "balanced, compensa el desbalance de clases",
            "42, para que los resultados se puedan reproducir",
        ],
    }))
    st.write("")
    nota("<b>Control de calidad.</b> El modelo se entrena solo con datos de entrenamiento y la semilla está fijada. El preprocesamiento viaja dentro del pipeline, así el sitio aplica las mismas transformaciones.")

# --------------------------------------------------------------- EVALUACIÓN
elif seccion == "Evaluación":
    encabezado("Evaluación", "Resultados sobre 1.409 clientes que el modelo nunca vio.", 4)
    izq, der = st.columns(2, gap="large")
    with izq:
        st.markdown("**Métricas**")
        metrica("Recall (objetivo 70 %)", 0.77, objetivo=0.70, color=TEAL)
        metrica("Accuracy", 0.759, color=BLUE)
        metrica("Precision", 0.532, color=AMBER)
        metrica("F1", 0.63, color=VIOLET)
        st.caption("La marca oscura indica el objetivo de recall. Se cumple el criterio de éxito.")
    with der:
        st.markdown("**Matriz de confusión**")
        html("""
        <div class="cm">
          <div></div><div class="cm-h">Predice: se queda</div><div class="cm-h">Predice: abandona</div>
          <div class="cm-v">Real: se queda</div>
          <div class="cm-c cm-ok">782<small>Aciertos</small></div>
          <div class="cm-c cm-fp">253<small>Falsos positivos</small></div>
          <div class="cm-v">Real: abandona</div>
          <div class="cm-c cm-fn">86<small>Falsos negativos</small></div>
          <div class="cm-c cm-ok">288<small>Abandonos detectados</small></div>
        </div>
        """)
    st.write("")
    c1, c2 = st.columns(2)
    with c1:
        tarjeta("86 falsos negativos", "Clientes que abandonaron sin ser detectados. Es el error más costoso para el negocio.", CORAL)
    with c2:
        tarjeta("253 falsos positivos", "Clientes a los que se ofrecería un descuento sin necesitarlo. Es el precio de priorizar el recall: aproximadamente la mitad de las alertas son falsas.", AMBER)
    st.write("")
    nota("<b>Control de calidad.</b> El modelo se evaluó con 1.409 clientes que no se usaron en el entrenamiento. "
         "El recall es de 77 % frente al 70 % esperado, por lo que <b>se cumple el criterio de éxito</b>.")
    st.write("")
    nota("<b>Limitaciones.</b> El dataset es de ejemplo y no representa necesariamente a una empresa real, y se evaluó con un solo corte de datos. Se puede mejorar ajustando el umbral o comparando otros algoritmos.", "warn")
    st.write("")
    with st.expander("Ver la matriz de confusión original (imagen)"):
        st.image(os.path.join(BASE, "matriz_confusion.png"), width=520)

# ------------------------------------------------------- PROBAR EL MODELO
elif seccion == "Probar el modelo":
    encabezado("Probar el modelo", "Elige un caso de ejemplo o ingresa los datos de un cliente: el resultado se actualiza al instante.", 5)

    SN = ["Yes", "No"]
    SERV = ["Yes", "No", "No internet service"]
    OPC = {
        "gender": ["Female", "Male"], "Partner": SN, "Dependents": SN, "PhoneService": SN,
        "MultipleLines": ["No", "Yes", "No phone service"],
        "InternetService": ["DSL", "Fiber optic", "No"],
        "OnlineSecurity": SERV, "OnlineBackup": SERV, "DeviceProtection": SERV,
        "TechSupport": SERV, "StreamingTV": SERV, "StreamingMovies": SERV,
        "Contract": ["Month-to-month", "One year", "Two year"],
        "PaperlessBilling": SN,
        "PaymentMethod": ["Electronic check", "Mailed check", "Bank transfer (automatic)", "Credit card (automatic)"],
    }

    # VERIFICAR que den riesgo alto, medio y bajo; ajustar si no
    CASOS = {
        "Cliente nuevo, contrato mensual": dict(
            gender="Female", SeniorCitizen=0, Partner="No", Dependents="No", tenure=2,
            PhoneService="Yes", MultipleLines="No", InternetService="Fiber optic",
            OnlineSecurity="No", OnlineBackup="No", DeviceProtection="No", TechSupport="No",
            StreamingTV="No", StreamingMovies="No", Contract="Month-to-month",
            PaperlessBilling="Yes", PaymentMethod="Electronic check", MonthlyCharges=75.0),
        "Cliente intermedio": dict(
            gender="Male", SeniorCitizen=0, Partner="Yes", Dependents="No", tenure=10,
            PhoneService="Yes", MultipleLines="Yes", InternetService="DSL",
            OnlineSecurity="No", OnlineBackup="Yes", DeviceProtection="No", TechSupport="No",
            StreamingTV="Yes", StreamingMovies="No", Contract="Month-to-month",
            PaperlessBilling="Yes", PaymentMethod="Electronic check", MonthlyCharges=80.0),
        "Cliente antiguo, contrato de 2 años": dict(
            gender="Female", SeniorCitizen=0, Partner="Yes", Dependents="Yes", tenure=60,
            PhoneService="Yes", MultipleLines="Yes", InternetService="DSL",
            OnlineSecurity="Yes", OnlineBackup="Yes", DeviceProtection="Yes", TechSupport="Yes",
            StreamingTV="No", StreamingMovies="No", Contract="Two year",
            PaperlessBilling="No", PaymentMethod="Credit card (automatic)", MonthlyCharges=60.0),
    }

    # Explicación breve de cada caso (requisito 4 del enunciado)
    EXPL = {
        "Cliente nuevo, contrato mensual": "Solo 2 meses de antigüedad, contrato mensual, internet de fibra óptica, "
            "sin servicios de seguridad ni soporte y pago con cheque electrónico. En los datos, este perfil se "
            "asocia con más abandonos: es un cliente poco comprometido.",
        "Cliente intermedio": "Perfil mixto: 10 meses de antigüedad con contrato mensual, un cobro mensual alto "
            "(80) y pago con cheque electrónico, factores que suben el riesgo. A su favor, tiene pareja, "
            "internet DSL y varios servicios adicionales. Los factores se compensan, por eso el riesgo es "
            "intermedio.",
        "Cliente antiguo, contrato de 2 años": "60 meses como cliente, contrato de 2 años, servicios de seguridad y "
            "soporte, y pago automático con tarjeta. Es un perfil estable y muy comprometido con la empresa.",
    }

    def cargar_caso(nombre):
        for k, v in CASOS[nombre].items():
            st.session_state[k] = v

    for k, v in CASOS["Cliente intermedio"].items():
        st.session_state.setdefault(k, v)

    st.caption("Casos de ejemplo")
    bcols = st.columns(len(CASOS))
    for col, nombre in zip(bcols, CASOS):
        col.button(nombre, on_click=cargar_caso, args=(nombre,), use_container_width=True)
    st.write("")

    izq, der = st.columns([3, 2], gap="large")

    with izq:
        with st.container(border=True):
            st.markdown("**Perfil del cliente**")
            a, b, c = st.columns(3)
            a.selectbox("Género", OPC["gender"], key="gender")
            b.selectbox("Adulto mayor", [0, 1], key="SeniorCitizen", format_func=lambda x: "Sí" if x else "No")
            c.selectbox("Tiene pareja", OPC["Partner"], key="Partner")
            a.selectbox("Personas a cargo", OPC["Dependents"], key="Dependents")
            b.number_input("Meses como cliente", 0, 100, key="tenure")
            c.number_input("Cobro mensual", 0.0, 200.0, step=1.0, key="MonthlyCharges")
        with st.container(border=True):
            st.markdown("**Servicios contratados**")
            a, b, c = st.columns(3)
            a.selectbox("Servicio telefónico", OPC["PhoneService"], key="PhoneService")
            b.selectbox("Varias líneas", OPC["MultipleLines"], key="MultipleLines")
            c.selectbox("Tipo de internet", OPC["InternetService"], key="InternetService")
            a.selectbox("Seguridad en línea", OPC["OnlineSecurity"], key="OnlineSecurity")
            b.selectbox("Respaldo en línea", OPC["OnlineBackup"], key="OnlineBackup")
            c.selectbox("Protección de dispositivos", OPC["DeviceProtection"], key="DeviceProtection")
            a.selectbox("Soporte técnico", OPC["TechSupport"], key="TechSupport")
            b.selectbox("TV en streaming", OPC["StreamingTV"], key="StreamingTV")
            c.selectbox("Películas en streaming", OPC["StreamingMovies"], key="StreamingMovies")
        with st.container(border=True):
            st.markdown("**Contrato y pago**")
            a, b, c = st.columns(3)
            a.selectbox("Contrato", OPC["Contract"], key="Contract")
            b.selectbox("Factura electrónica", OPC["PaperlessBilling"], key="PaperlessBilling")
            c.selectbox("Método de pago", OPC["PaymentMethod"], key="PaymentMethod")
        st.caption("El total cobrado se estima como meses × cobro mensual. Si no hay internet o teléfono, "
                   "los servicios relacionados se ajustan automáticamente.")

    s = st.session_state
    fila = {k: s[k] for k in [
        "gender", "SeniorCitizen", "Partner", "Dependents", "tenure", "PhoneService",
        "MultipleLines", "InternetService", "OnlineSecurity", "OnlineBackup",
        "DeviceProtection", "TechSupport", "StreamingTV", "StreamingMovies", "Contract",
        "PaperlessBilling", "PaymentMethod", "MonthlyCharges"]}
    if fila["InternetService"] == "No":
        for k in ["OnlineSecurity", "OnlineBackup", "DeviceProtection", "TechSupport", "StreamingTV", "StreamingMovies"]:
            fila[k] = "No internet service"
    if fila["PhoneService"] == "No":
        fila["MultipleLines"] = "No phone service"
    fila["TotalCharges"] = float(fila["tenure"]) * float(fila["MonthlyCharges"])
    prob = float(cargar_modelo().predict_proba(pd.DataFrame([fila]))[0][1])

    if prob >= 0.70:
        color, nivel, fondo = HIGH, "Riesgo alto", "#FBEAE8"
        reco = "Contactar al cliente y ofrecerle un descuento a cambio de un contrato anual."
    elif prob >= 0.40:
        color, nivel, fondo = MID, "Riesgo medio", "#FBF3DF"
        reco = "Enviar una encuesta de satisfacción o una oferta ligera, por ejemplo un servicio adicional gratis por un tiempo."
    else:
        color, nivel, fondo = LOW, "Riesgo bajo", "#E4F3EC"
        reco = "No se requiere acción. Mantener el servicio habitual."

    chips = "".join(f'<span class="chip">{t}</span>' for t in [
        f'{fila["tenure"]} meses', f'${fila["MonthlyCharges"]:.0f}/mes', fila["Contract"],
        fila["InternetService"], fila["PaymentMethod"]])

    with der:
        html(f"""
        <div class="result">
          {gauge(prob, color)}
          <div><span class="pill" style="background:{fondo};color:{color}">{nivel}</span></div>
          <div class="reco" style="background:{fondo};color:{INK}"><b>Qué hacer.</b> {reco}</div>
          <div style="margin-top:14px;text-align:left">{chips}</div>
        </div>
        """)
        st.caption("Las marcas del medidor están en 40 % y 70 %. La predicción es una ayuda para decidir, no una decisión automática.")
        caso_act = next((n for n, c in CASOS.items() if all(s[k] == v for k, v in c.items())), None)
        if caso_act:
            tarjeta(f"Sobre este caso: {caso_act}", EXPL[caso_act], color)

    st.write("")
    nota("<b>Control de calidad.</b> Los casos de prueba producen en el sitio el mismo resultado que en el entorno de "
         "entrenamiento, porque el sitio carga el mismo modelo guardado (pipeline con su preprocesamiento).")

# ---------------------------------------------------------------- MONITOREO
elif seccion == "Monitoreo":
    encabezado("Monitoreo y mantenimiento", "Cómo saber cuándo el modelo dejó de ser confiable.", 6)
    tarjeta("Qué podría cambiar", "Los precios, los planes y las ofertas de la empresa y de la competencia, y el comportamiento de los clientes con el tiempo.", BLUE)
    subtitulo("Señales para reentrenar")
    tabla(pd.DataFrame({
        "Indicador": ["Recall mensual sobre clientes reales", "Tasa real de abandono", "Distribución de las variables de entrada"],
        "Umbral de alerta": ["Baja de 65 %", "Cambia más de 5 puntos respecto al 26,5 % de entrenamiento",
                             "Cambio notable en contratos, cobros o antigüedad"],
        "Acción": ["Reentrenar el modelo", "Revisar y reentrenar", "Revisar los datos y reentrenar"],
    }))
    st.write("")
    nota("<b>Control de calidad.</b> Se definió el indicador que se vigilaría (recall mensual) y el valor a partir del cual "
         "se reentrenaría el modelo (menos de 65 %).")
    subtitulo("Riesgos éticos")
    c1, c2, c3 = st.columns(3)
    with c1:
        tarjeta("Trato desigual", "Usar la predicción para negar servicio o dar peor trato a ciertos clientes. Se usa solo para ofrecer beneficios.", CORAL)
    with c2:
        tarjeta("Sesgos", "Variables como género o edad pueden generar diferencias injustas. Hay que revisar los resultados por grupo.", AMBER)
    with c3:
        tarjeta("Datos personales", "La información de los clientes se trata con confidencialidad.", VIOLET)

html('<div class="footer"><span>Proyecto final · Machine Learning · CRISP-ML(Q)</span>'
     '<span>Dataset: Telco Customer Churn (Kaggle, IBM Sample Data)</span></div>')
