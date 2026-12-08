import os
import joblib
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Predicción de abandono de clientes", page_icon="📉", layout="wide")

BASE = os.path.dirname(os.path.abspath(__file__))


@st.cache_resource
def cargar_modelo():
    return joblib.load(os.path.join(BASE, "modelo.joblib"))


SECCIONES = [
    "Inicio",
    "Problema y datos",
    "Preparación",
    "Modelo",
    "Evaluación",
    "Probar el modelo",
    "Monitoreo",
]
seccion = st.sidebar.radio("Secciones", SECCIONES)

# ------------------------------------------------------------------ INICIO
if seccion == "Inicio":
    st.title("Predicción de abandono de clientes (Telco Churn)")
    st.write(
        "Proyecto final de la asignatura. Se desarrolla un modelo de Machine Learning "
        "siguiendo las fases de CRISP-ML(Q) y se publica para que cualquier persona "
        "pueda probarlo."
    )
    st.subheader("Integrantes")
    st.write("- Nombre 1\n- Nombre 2\n- Nombre 3")  # EDITAR
    st.subheader("Resumen")
    st.write(
        "Una empresa de telecomunicaciones quiere decidir a qué clientes ofrecer un "
        "descuento a cambio de un contrato anual para evitar que abandonen el servicio. "
        "El modelo estima la probabilidad de abandono de cada cliente y sugiere una acción."
    )
    st.info("Usa el menú de la izquierda para recorrer cada fase. La sección 'Probar el modelo' permite hacer predicciones.")

# --------------------------------------------------------- PROBLEMA Y DATOS
elif seccion == "Problema y datos":
    st.title("Fase 1: Problema y datos")
    st.subheader("Decisión de negocio")
    st.write(
        "¿A qué clientes de una empresa de telecomunicaciones ofrecer un descuento a "
        "cambio de un contrato anual para evitar que abandonen el servicio?"
    )
    st.subheader("Criterio de éxito")
    st.write("Recall ≥ 70 % en la clase «abandona» sobre los datos de prueba.")
    st.subheader("Origen del dataset")
    st.write(
        "Telco Customer Churn, Kaggle (blastchar), IBM Sample Data. "
        "7.043 filas y 21 columnas; cada fila es un cliente. "
        "https://www.kaggle.com/datasets/blastchar/telco-customer-churn"
    )
    st.subheader("Verificación del dataset")
    st.table(pd.DataFrame({
        "Control": ["Tamaño", "Valores nulos", "Tipos de dato", "Variable objetivo"],
        "Resultado": [
            "7.043 filas y 21 columnas",
            "0 aparentes; 11 filas con TotalCharges vacío (texto en blanco)",
            "18 de texto, 2 enteras y 1 decimal (TotalCharges venía como texto)",
            "Churn: 73,5 % No y 26,5 % Yes (desbalance moderado)",
        ],
    }))
    st.subheader("Variables")
    st.table(pd.DataFrame({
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
    st.success("Control de calidad: el dataset contiene la información necesaria para la decisión y la variable objetivo está definida.")

# -------------------------------------------------------------- PREPARACIÓN
elif seccion == "Preparación":
    st.title("Fase 2: Preparación de los datos")
    st.table(pd.DataFrame({
        "Paso": [
            "TotalCharges a número y 11 vacíos rellenados con 0",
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
            "Mantiene la proporción de abandono (26,5 %) en entrenamiento y prueba",
        ],
    }))
    st.write("Resultado: 5.634 filas de entrenamiento y 1.409 de prueba, con 0,2654 de abandono en ambos conjuntos.")
    st.success("Control de calidad: no quedan nulos, Churn no está entre las variables de entrada y el preprocesamiento se ajusta solo con datos de entrenamiento (dentro del pipeline).")

# ------------------------------------------------------------------- MODELO
elif seccion == "Modelo":
    st.title("Fase 3: Modelo")
    st.write("Algoritmo: **Random Forest** (clasificación), dentro de un pipeline junto con el preprocesamiento.")
    st.table(pd.DataFrame({
        "Elemento": ["Por qué este algoritmo", "n_estimators", "max_depth", "class_weight", "random_state"],
        "Detalle": [
            "Maneja variables mixtas, captura relaciones no lineales y entrega probabilidades",
            "200", "8 (limita el sobreajuste)",
            "balanced (compensa el desbalance de clases)", "42 (reproducibilidad)",
        ],
    }))
    st.success("Control de calidad: el modelo se entrena solo con datos de entrenamiento y la semilla está fijada.")

# --------------------------------------------------------------- EVALUACIÓN
elif seccion == "Evaluación":
    st.title("Fase 4: Evaluación")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Accuracy", "0,759")
    c2.metric("Recall", "0,77")
    c3.metric("Precision", "0,532")
    c4.metric("F1", "0,63")
    st.image(os.path.join(BASE, "matriz_confusion.png"), caption="Matriz de confusión sobre los datos de prueba", width=520)
    st.write(
        "- **86 falsos negativos:** clientes que abandonaron sin ser detectados (el error más costoso).\n"
        "- **253 falsos positivos:** clientes a los que se ofrecería un descuento sin necesitarlo."
    )
    st.success(
        "Se cumple el criterio de éxito: recall de 77 % frente al 70 % esperado. El modelo detecta a "
        "3 de cada 4 clientes que abandonan, a costa de una precision de 53 %."
    )
    st.warning(
        "Limitaciones: el dataset es de ejemplo y no representa necesariamente a una empresa real; "
        "se evaluó con un solo corte de datos. Se podría mejorar ajustando el umbral o comparando otros algoritmos."
    )

# ------------------------------------------------------- PROBAR EL MODELO
elif seccion == "Probar el modelo":
    st.title("Fase 5: Probar el modelo")

    SN = ["Yes", "No"]
    SERV = ["Yes", "No", "No internet service"]
    OPC = {
        "gender": ["Female", "Male"],
        "Partner": SN, "Dependents": SN, "PhoneService": SN,
        "MultipleLines": ["No", "Yes", "No phone service"],
        "InternetService": ["DSL", "Fiber optic", "No"],
        "OnlineSecurity": SERV, "OnlineBackup": SERV, "DeviceProtection": SERV,
        "TechSupport": SERV, "StreamingTV": SERV, "StreamingMovies": SERV,
        "Contract": ["Month-to-month", "One year", "Two year"],
        "PaperlessBilling": SN,
        "PaymentMethod": ["Electronic check", "Mailed check",
                          "Bank transfer (automatic)", "Credit card (automatic)"],
    }

    # Casos precargados (VERIFICAR que den riesgo alto, medio y bajo; ajustar si no)
    CASOS = {
        "Caso 1: cliente nuevo, contrato mensual": dict(
            gender="Female", SeniorCitizen=0, Partner="No", Dependents="No", tenure=2,
            PhoneService="Yes", MultipleLines="No", InternetService="Fiber optic",
            OnlineSecurity="No", OnlineBackup="No", DeviceProtection="No", TechSupport="No",
            StreamingTV="No", StreamingMovies="No", Contract="Month-to-month",
            PaperlessBilling="Yes", PaymentMethod="Electronic check", MonthlyCharges=75.0),
        "Caso 2: cliente intermedio": dict(
            gender="Male", SeniorCitizen=0, Partner="Yes", Dependents="No", tenure=15,
            PhoneService="Yes", MultipleLines="Yes", InternetService="DSL",
            OnlineSecurity="No", OnlineBackup="Yes", DeviceProtection="No", TechSupport="No",
            StreamingTV="Yes", StreamingMovies="No", Contract="Month-to-month",
            PaperlessBilling="Yes", PaymentMethod="Mailed check", MonthlyCharges=65.0),
        "Caso 3: cliente antiguo, contrato de 2 años": dict(
            gender="Female", SeniorCitizen=0, Partner="Yes", Dependents="Yes", tenure=60,
            PhoneService="Yes", MultipleLines="Yes", InternetService="DSL",
            OnlineSecurity="Yes", OnlineBackup="Yes", DeviceProtection="Yes", TechSupport="Yes",
            StreamingTV="No", StreamingMovies="No", Contract="Two year",
            PaperlessBilling="No", PaymentMethod="Credit card (automatic)", MonthlyCharges=60.0),
    }

    def cargar_caso(nombre):
        for k, v in CASOS[nombre].items():
            st.session_state[k] = v

    st.write("Elige un caso de ejemplo o completa el formulario con los datos de un cliente.")
    cols = st.columns(len(CASOS))
    for col, nombre in zip(cols, CASOS):
        col.button(nombre, on_click=cargar_caso, args=(nombre,), use_container_width=True)

    # Valores iniciales (primera carga)
    for k, v in CASOS["Caso 2: cliente intermedio"].items():
        st.session_state.setdefault(k, v)

    st.subheader("Datos del cliente")
    a, b, c = st.columns(3)
    with a:
        st.selectbox("Género", OPC["gender"], key="gender")
        st.selectbox("Adulto mayor", [0, 1], key="SeniorCitizen", format_func=lambda x: "Sí" if x else "No")
        st.selectbox("Tiene pareja", OPC["Partner"], key="Partner")
        st.selectbox("Personas a cargo", OPC["Dependents"], key="Dependents")
        st.number_input("Meses como cliente", 0, 100, key="tenure")
        st.number_input("Cobro mensual", 0.0, 200.0, step=1.0, key="MonthlyCharges")
    with b:
        st.selectbox("Servicio telefónico", OPC["PhoneService"], key="PhoneService")
        st.selectbox("Varias líneas", OPC["MultipleLines"], key="MultipleLines")
        st.selectbox("Tipo de internet", OPC["InternetService"], key="InternetService")
        st.selectbox("Seguridad en línea", OPC["OnlineSecurity"], key="OnlineSecurity")
        st.selectbox("Respaldo en línea", OPC["OnlineBackup"], key="OnlineBackup")
        st.selectbox("Protección de dispositivos", OPC["DeviceProtection"], key="DeviceProtection")
    with c:
        st.selectbox("Soporte técnico", OPC["TechSupport"], key="TechSupport")
        st.selectbox("TV en streaming", OPC["StreamingTV"], key="StreamingTV")
        st.selectbox("Películas en streaming", OPC["StreamingMovies"], key="StreamingMovies")
        st.selectbox("Contrato", OPC["Contract"], key="Contract")
        st.selectbox("Factura electrónica", OPC["PaperlessBilling"], key="PaperlessBilling")
        st.selectbox("Método de pago", OPC["PaymentMethod"], key="PaymentMethod")

    st.caption("El total cobrado se estima como meses × cobro mensual. Si no hay internet o teléfono, "
               "los servicios relacionados se ajustan automáticamente a «No internet service» / «No phone service».")

    if st.button("Calcular riesgo de abandono", type="primary"):
        s = st.session_state
        fila = {k: s[k] for k in [
            "gender", "SeniorCitizen", "Partner", "Dependents", "tenure", "PhoneService",
            "MultipleLines", "InternetService", "OnlineSecurity", "OnlineBackup",
            "DeviceProtection", "TechSupport", "StreamingTV", "StreamingMovies", "Contract",
            "PaperlessBilling", "PaymentMethod", "MonthlyCharges"]}
        if fila["InternetService"] == "No":
            for k in ["OnlineSecurity", "OnlineBackup", "DeviceProtection",
                      "TechSupport", "StreamingTV", "StreamingMovies"]:
                fila[k] = "No internet service"
        if fila["PhoneService"] == "No":
            fila["MultipleLines"] = "No phone service"
        fila["TotalCharges"] = float(fila["tenure"]) * float(fila["MonthlyCharges"])

        X = pd.DataFrame([fila])
        prob = float(cargar_modelo().predict_proba(X)[0][1])

        st.subheader("Resultado")
        st.metric("Probabilidad de abandono", f"{prob:.0%}")
        st.progress(min(max(prob, 0.0), 1.0))

        if prob >= 0.70:
            st.error("**Riesgo ALTO.** Recomendación: contactar al cliente y ofrecer un descuento a cambio de un contrato anual.")
        elif prob >= 0.40:
            st.warning("**Riesgo MEDIO.** Recomendación: enviar una encuesta de satisfacción o una oferta ligera (por ejemplo, un servicio adicional gratuito por un tiempo).")
        else:
            st.success("**Riesgo BAJO.** Recomendación: no se requiere acción; mantener el servicio habitual.")
        st.caption("Umbrales: ≥ 70 % alto, 40 %–70 % medio, < 40 % bajo. La predicción es una ayuda para decidir, no una decisión automática.")

# ---------------------------------------------------------------- MONITOREO
elif seccion == "Monitoreo":
    st.title("Fase 6: Monitoreo y mantenimiento")
    st.subheader("Qué podría cambiar")
    st.write("Precios, planes y ofertas de la empresa y de la competencia, y el comportamiento de los clientes con el tiempo.")
    st.subheader("Señales para reentrenar")
    st.table(pd.DataFrame({
        "Indicador": ["Recall mensual sobre clientes reales", "Tasa real de abandono", "Distribución de las variables de entrada"],
        "Umbral de alerta": ["Baja de 65 %", "Cambia más de 5 puntos respecto al 26,5 % de entrenamiento",
                             "Cambio notable en contratos, cobros o antigüedad"],
        "Acción": ["Reentrenar el modelo", "Revisar y reentrenar", "Revisar los datos y reentrenar"],
    }))
    st.subheader("Riesgos éticos")
    st.write(
        "- Usar la predicción para negar servicio o dar peor trato a ciertos clientes.\n"
        "- Sesgos por variables como género o edad: el modelo se usa solo para ofrecer beneficios, no para castigar.\n"
        "- Datos personales: tratarlos con confidencialidad."
    )
