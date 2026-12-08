import math
import os

import joblib
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Predicción de abandono de clientes", page_icon="📶", layout="wide")

BASE = os.path.dirname(os.path.abspath(__file__))

INK, TEAL, MUTED, LINE = "#0F2438", "#0B7A75", "#5B6B7B", "#E2E8EE"
LOW, MID, HIGH = "#2E8B6A", "#D99A1E", "#C8443B"

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&display=swap');
html, body, [class*="css"], .stApp, button, input, select, textarea {
  font-family: 'Manrope', 'Segoe UI', system-ui, sans-serif !important;
}
#MainMenu, footer {visibility: hidden;}
header[data-testid="stHeader"] {background: transparent;}
.block-container {max-width: 1100px; padding-top: 2rem; padding-bottom: 4rem;}
section[data-testid="stSidebar"] {border-right: 1px solid #E2E8EE;}

.brand {font-weight: 800; font-size: 1.15rem; color: #0F2438; letter-spacing: -0.01em;}
.brand-sub {color: #5B6B7B; font-size: .85rem; margin-bottom: 1rem;}

.hero {background: #0F2438; color: #fff; border-radius: 20px; padding: 44px 48px;
  display: flex; flex-wrap: wrap; gap: 32px; align-items: flex-end; justify-content: space-between;}
.hero-title {font-size: 2.5rem; line-height: 1.1; font-weight: 800; letter-spacing: -0.02em; max-width: 560px;}
.hero-text {margin-top: 16px; color: #C5D2DE; font-size: 1.02rem; line-height: 1.6; max-width: 540px;}
.bars {display: flex; gap: 10px; align-items: flex-end; height: 130px;}
.bars span {width: 20px; border-radius: 6px; background: #3FC1B8; display: block;}
.bars span.off {background: #2B4258;}

.page-title {font-size: 2rem; font-weight: 800; letter-spacing: -0.02em; color: #0F2438; margin: 0;}
.page-sub {color: #5B6B7B; font-size: 1.02rem; margin: 6px 0 24px 0; max-width: 680px; line-height: 1.5;}

.card {background: #fff; border: 1px solid #E2E8EE; border-radius: 14px; padding: 20px 22px; height: 100%;}
.card-title {font-weight: 700; color: #0F2438; margin-bottom: 6px; font-size: 1.02rem;}
.card p, .card li {color: #3B4C5C; line-height: 1.55; font-size: .96rem;}
.card p {margin: 0;}
.step {display: flex; gap: 14px; align-items: flex-start;}
.step-n {flex: 0 0 34px; height: 34px; border-radius: 50%; background: #E3F2F1; color: #0B7A75;
  font-weight: 800; display: flex; align-items: center; justify-content: center;}
.note {border-left: 4px solid #0B7A75; background: #fff; border-radius: 6px 14px 14px 6px;
  padding: 14px 18px; color: #3B4C5C; line-height: 1.55; border-top: 1px solid #E2E8EE;
  border-right: 1px solid #E2E8EE; border-bottom: 1px solid #E2E8EE;}
.note.warn {border-left-color: #D99A1E;}
.pill {display: inline-block; padding: 3px 12px; border-radius: 999px; font-size: .8rem; font-weight: 700;}

.bar-wrap {position: relative; height: 14px; background: #E8EDF2; border-radius: 999px; margin: 14px 0 6px 0;}
.bar-fill {height: 14px; border-radius: 999px; background: #0B7A75;}
.bar-target {position: absolute; top: -5px; width: 3px; height: 24px; background: #0F2438; border-radius: 2px;}

.result {background: #fff; border: 1px solid #E2E8EE; border-radius: 18px; padding: 22px; text-align: center;}
.reco {border-radius: 14px; padding: 14px 16px; text-align: left; margin-top: 8px; line-height: 1.5; font-size: .96rem;}

[data-testid="stTable"] table {border: 1px solid #E2E8EE; border-radius: 12px; border-collapse: separate;
  border-spacing: 0; overflow: hidden; width: 100%; background: #fff;}
[data-testid="stTable"] th, [data-testid="stTable"] td {padding: 10px 14px; border-bottom: 1px solid #EEF2F6; font-size: .95rem;}
[data-testid="stTable"] thead th {background: #F4F6F8; color: #0F2438; font-weight: 700;}
[data-testid="stTable"] tbody th {font-weight: 700; color: #0F2438; text-align: left;}
div.stButton > button {border-radius: 10px; font-weight: 600; border: 1px solid #CBD5DE;}
div.stButton > button:hover {border-color: #0B7A75; color: #0B7A75;}
</style>
"""


def html(s):
    st.markdown("\n".join(line.strip() for line in s.splitlines() if line.strip()), unsafe_allow_html=True)


def encabezado(titulo, sub):
    html(f'<div class="page-title">{titulo}</div><div class="page-sub">{sub}</div>')


def tabla(df):
    st.table(df.set_index(df.columns[0]))


def nota(texto, tipo=""):
    html(f'<div class="note {tipo}">{texto}</div>')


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
with st.sidebar:
    html('<div class="brand">Churn Telco</div><div class="brand-sub">Proyecto final · Machine Learning</div>')
    seccion = st.radio("Secciones", SECCIONES, label_visibility="collapsed")

# ------------------------------------------------------------------ INICIO
if seccion == "Inicio":
    html("""
    <div class="hero">
      <div>
        <div class="hero-title">¿Qué clientes están a punto de irse?</div>
        <div class="hero-text">Un modelo de Machine Learning estima la probabilidad de que un cliente de telecomunicaciones abandone el servicio y sugiere qué hacer para retenerlo.</div>
      </div>
      <div class="bars">
        <span style="height:28%"></span><span style="height:46%"></span><span style="height:64%"></span>
        <span class="off" style="height:82%"></span><span class="off" style="height:100%"></span>
      </div>
    </div>
    """)
    st.write("")
    st.subheader("Recorrido del proyecto")
    st.caption("Seguimos las fases de CRISP-ML(Q). Usa el menú lateral para recorrerlas.")
    fases = [
        ("1", "Problema y datos", "La decisión de negocio, el criterio de éxito y el origen del dataset."),
        ("2", "Preparación", "Limpieza, codificación y división de los datos."),
        ("3", "Modelo", "Random Forest dentro de un pipeline reproducible."),
        ("4", "Evaluación", "Recall de 77 % frente al 70 % esperado."),
        ("5", "Probar el modelo", "Ingresa un cliente y recibe una recomendación."),
        ("6", "Monitoreo", "Cuándo reentrenar y qué riesgos vigilar."),
    ]
    for fila in (fases[:3], fases[3:]):
        cols = st.columns(3)
        for col, (n, t, d) in zip(cols, fila):
            with col:
                html(f'<div class="card"><div class="step"><div class="step-n">{n}</div>'
                     f'<div><div class="card-title">{t}</div><p>{d}</p></div></div></div>')
        st.write("")
    st.subheader("Integrantes")
    st.write("Nombre 1 · Nombre 2 · Nombre 3")  # EDITAR

# --------------------------------------------------------- PROBLEMA Y DATOS
elif seccion == "Problema y datos":
    encabezado("Problema y datos", "Fase 1. Qué decisión se quiere apoyar y con qué información.")
    c1, c2 = st.columns(2)
    with c1:
        html('<div class="card"><div class="card-title">Decisión de negocio</div>'
             '<p>¿A qué clientes ofrecer un descuento a cambio de un contrato anual para evitar que abandonen el servicio?</p></div>')
    with c2:
        html('<div class="card"><div class="card-title">Criterio de éxito</div>'
             '<p>Recall de al menos 70 % en la clase «abandona» sobre los datos de prueba. Lo costoso es no detectar a un cliente que se va.</p></div>')
    st.write("")
    html('<div class="card"><div class="card-title">Origen del dataset</div>'
         '<p>Telco Customer Churn, Kaggle (blastchar), IBM Sample Data. 7.043 clientes y 21 columnas. '
         'kaggle.com/datasets/blastchar/telco-customer-churn</p></div>')
    st.subheader("Verificación del dataset")
    tabla(pd.DataFrame({
        "Control": ["Tamaño", "Valores nulos", "Tipos de dato", "Variable objetivo"],
        "Resultado": [
            "7.043 filas y 21 columnas",
            "0 aparentes; 11 filas con TotalCharges en blanco",
            "18 de texto, 2 enteras y 1 decimal (TotalCharges venía como texto)",
            "Churn: 73,5 % No y 26,5 % Yes (desbalance moderado)",
        ],
    }))
    with st.expander("Ver las 21 variables"):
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
    encabezado("Preparación de los datos", "Fase 2. Cada paso con su justificación.")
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
    c1, c2 = st.columns(2)
    with c1:
        html('<div class="card"><div class="card-title">Entrenamiento</div><p>5.634 clientes, con 26,5 % de abandono.</p></div>')
    with c2:
        html('<div class="card"><div class="card-title">Prueba</div><p>1.409 clientes, con 26,5 % de abandono.</p></div>')
    st.write("")
    nota("<b>Control de calidad.</b> No quedan nulos, Churn no está entre las variables de entrada y el preprocesamiento se ajusta solo con datos de entrenamiento, dentro del pipeline.")

# ------------------------------------------------------------------- MODELO
elif seccion == "Modelo":
    encabezado("Modelo", "Fase 3. Aprendizaje supervisado: clasificación con Random Forest.")
    html('<div class="card"><div class="card-title">Por qué Random Forest</div>'
         '<p>Maneja variables numéricas y categóricas, captura relaciones no lineales y entrega probabilidades, que es lo que la decisión necesita.</p></div>')
    st.write("")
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
    encabezado("Evaluación", "Fase 4. Resultados sobre 1.409 clientes que el modelo nunca vio.")
    c1, c2 = st.columns([3, 2])
    with c1:
        html(f"""
        <div class="card">
          <div class="card-title">Recall: 77 %</div>
          <p>De los 374 clientes que abandonaron, el modelo detectó 288.</p>
          <div class="bar-wrap"><div class="bar-fill" style="width:77%"></div><div class="bar-target" style="left:70%"></div></div>
          <p style="font-size:.85rem;color:{MUTED}">La marca oscura indica el objetivo de 70 %. Se cumple el criterio de éxito.</p>
        </div>
        """)
    with c2:
        html("""
        <div class="card"><table style="width:100%;border-collapse:collapse">
        <tr><td>Accuracy</td><td style="text-align:right"><b>0,759</b></td></tr>
        <tr><td>Precision</td><td style="text-align:right"><b>0,532</b></td></tr>
        <tr><td>F1</td><td style="text-align:right"><b>0,63</b></td></tr>
        </table></div>
        """)
    st.write("")
    c3, c4 = st.columns([1, 1])
    with c3:
        st.image(os.path.join(BASE, "matriz_confusion.png"), caption="Matriz de confusión sobre los datos de prueba")
    with c4:
        html('<div class="card"><div class="card-title">86 falsos negativos</div>'
             '<p>Clientes que abandonaron sin ser detectados. Es el error más costoso para el negocio.</p></div>')
        st.write("")
        html('<div class="card"><div class="card-title">253 falsos positivos</div>'
             '<p>Clientes a los que se ofrecería un descuento sin necesitarlo. Es el precio de priorizar el recall: aproximadamente la mitad de las alertas son falsas.</p></div>')
    st.write("")
    nota("<b>Limitaciones.</b> El dataset es de ejemplo y no representa necesariamente a una empresa real, y se evaluó con un solo corte de datos. Se puede mejorar ajustando el umbral o comparando otros algoritmos.", "warn")

# ------------------------------------------------------- PROBAR EL MODELO
elif seccion == "Probar el modelo":
    encabezado("Probar el modelo", "Fase 5. Elige un caso de ejemplo o ingresa los datos de un cliente: el resultado se actualiza al instante.")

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
            gender="Male", SeniorCitizen=0, Partner="Yes", Dependents="No", tenure=15,
            PhoneService="Yes", MultipleLines="Yes", InternetService="DSL",
            OnlineSecurity="No", OnlineBackup="Yes", DeviceProtection="No", TechSupport="No",
            StreamingTV="Yes", StreamingMovies="No", Contract="Month-to-month",
            PaperlessBilling="Yes", PaymentMethod="Mailed check", MonthlyCharges=65.0),
        "Cliente antiguo, contrato de 2 años": dict(
            gender="Female", SeniorCitizen=0, Partner="Yes", Dependents="Yes", tenure=60,
            PhoneService="Yes", MultipleLines="Yes", InternetService="DSL",
            OnlineSecurity="Yes", OnlineBackup="Yes", DeviceProtection="Yes", TechSupport="Yes",
            StreamingTV="No", StreamingMovies="No", Contract="Two year",
            PaperlessBilling="No", PaymentMethod="Credit card (automatic)", MonthlyCharges=60.0),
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

    with der:
        html(f"""
        <div class="result">
          {gauge(prob, color)}
          <div><span class="pill" style="background:{fondo};color:{color}">{nivel}</span></div>
          <div class="reco" style="background:{fondo};color:{INK}"><b>Qué hacer.</b> {reco}</div>
        </div>
        """)
        st.caption("Las marcas del medidor están en 40 % y 70 %. La predicción es una ayuda para decidir, no una decisión automática.")

# ---------------------------------------------------------------- MONITOREO
elif seccion == "Monitoreo":
    encabezado("Monitoreo y mantenimiento", "Fase 6. Cómo saber cuándo el modelo dejó de ser confiable.")
    html('<div class="card"><div class="card-title">Qué podría cambiar</div>'
         '<p>Los precios, los planes y las ofertas de la empresa y de la competencia, y el comportamiento de los clientes con el tiempo.</p></div>')
    st.subheader("Señales para reentrenar")
    tabla(pd.DataFrame({
        "Indicador": ["Recall mensual sobre clientes reales", "Tasa real de abandono", "Distribución de las variables de entrada"],
        "Umbral de alerta": ["Baja de 65 %", "Cambia más de 5 puntos respecto al 26,5 % de entrenamiento",
                             "Cambio notable en contratos, cobros o antigüedad"],
        "Acción": ["Reentrenar el modelo", "Revisar y reentrenar", "Revisar los datos y reentrenar"],
    }))
    st.subheader("Riesgos éticos")
    c1, c2, c3 = st.columns(3)
    with c1:
        html('<div class="card"><div class="card-title">Trato desigual</div><p>Usar la predicción para negar servicio o dar peor trato a ciertos clientes. Se usa solo para ofrecer beneficios.</p></div>')
    with c2:
        html('<div class="card"><div class="card-title">Sesgos</div><p>Variables como género o edad pueden generar diferencias injustas. Hay que revisar los resultados por grupo.</p></div>')
    with c3:
        html('<div class="card"><div class="card-title">Datos personales</div><p>La información de los clientes se trata con confidencialidad.</p></div>')
