import streamlit as st
import pandas as pd
import random
from datetime import datetime, date, timedelta

# Configuración de la página
st.set_page_config(page_title="Pakar Planner & Monitor", layout="wide", page_icon="🏭")

# --- 1. GESTIÓN DE LA SEMILLA (EL TRUCO DE MAGIA) ---
# Esto se ejecuta solo al dar F5 o al abrir la app por primera vez.
if 'world_seed' not in st.session_state:
    st.session_state.world_seed = random.randint(1, 100000)

# Función para forzar un nuevo escenario con el botón
def reset_world():
    st.session_state.world_seed = random.randint(1, 100000)
    # Limpiamos caché de datos para que se regeneren con la nueva semilla
    if 'data_cache' in st.session_state:
        del st.session_state.data_cache

# --- 2. SIMULACIÓN DE DATOS ---
def get_data_por_fecha(selected_date):
    nombres = [
        "MONFIL COYAC IGNACIO", "MARTINEZ VAZQUEZ ARMANDO", "HERNANDEZ HERNANDEZ JULIO",
        "MENDEZ REYES FLABIO", "SANCHEZ ROMERO ISRAEL", "FLORES HERNANDEZ CLAUDIA",
        "HERNANDEZ CORDERO ERICKA", "DE LA LUZ DIAZ PAMELA", "FREYRE DIEGO JERUSALEM",
        "DOMINGUEZ MARQUEZ MARICARMEN"
    ]
    areas = ["RECEPCIÓN", "ALMACÉN", "EMBARQUES"]
    
    today = date.today()
    
    # --- LA CLAVE DEL COMPORTAMIENTO ---
    # Usamos la semilla de sesión + la fecha seleccionada.
    # 1. Si cambias de fecha: El input cambia -> Datos consistentes para esa fecha.
    # 2. Si das F5: La 'world_seed' cambia -> Todo el escenario cambia.
    seed_para_fecha = st.session_state.world_seed + int(selected_date.strftime('%Y%m%d'))
    random.seed(seed_para_fecha)
    
    data = []
    for nombre in nombres:
        estado = "🟢 Presente"
        incidencia = "Ninguna"
        hora = "08:00"

        # Lógica PASADO
        if selected_date < today:
            if random.random() > 0.8:
                estado = "🔴 Ausente"
                incidencia = random.choice(["Falta Injustificada", "Incapacidad"])
                hora = "--:--"
        
        # Lógica FUTURO
        elif selected_date > today:
            estado = "⚪ Programado"
            hora = "--:--"
            if random.random() > 0.85: 
                estado = "🏖️ Vacaciones"
                incidencia = "Vacaciones Aprobadas"

        # Lógica HOY
        else:
            if random.random() > 0.8:
                estado = "🔴 Ausente"
                hora = "--:--"
            elif random.random() > 0.6:
                estado = "🟡 Retardo"
                hora = "08:15"
        
        data.append({
            "Nombre": nombre,
            "Área": random.choice(areas),
            "Turno": "MATUTINO",
            "Hora": hora,
            "Estado": estado,
            "Incidencia": incidencia
        })
    
    return pd.DataFrame(data)

# --- 3. SIDEBAR ---
st.sidebar.title("🏭 Pakar Ops")
st.sidebar.markdown("---")

# Botón para cambiar escenario manualmente
if st.sidebar.button("🔄 Generar Nuevo Escenario"):
    reset_world()
    st.rerun() # Recarga la app inmediatamente

fecha_seleccionada = st.sidebar.date_input("Fecha de Gestión", date.today())
area_filter = st.sidebar.selectbox("Filtrar Área", ["Todas", "ALMACÉN", "RECEPCIÓN", "EMBARQUES"])

# Generar datos siempre frescos basados en la semilla + fecha
# Ya no usamos caché estricto aquí porque la semilla controla la consistencia
df = get_data_por_fecha(fecha_seleccionada)

# Filtrado visual
if area_filter != "Todas":
    df = df[df["Área"] == area_filter]

# --- 4. CÁLCULOS (KPIs) ---
total_personal = len(df)
if fecha_seleccionada > date.today():
    no_disponibles = len(df[df["Incidencia"] != "Ninguna"])
    presentes = total_personal - no_disponibles
else:
    presentes = len(df[df["Estado"].str.contains("Presente") | df["Estado"].str.contains("Retardo")])

cobertura = (presentes / total_personal) * 100 if total_personal > 0 else 0

# --- 5. VISUALIZACIÓN ---
st.title(f"Gestión: {fecha_seleccionada.strftime('%d-%b-%Y')}")

c1, c2, c3 = st.columns(3)
c1.metric("Personal Total", total_personal)
c2.metric("Personal Activo", presentes, delta=f"{cobertura:.1f}% Cobertura")

if cobertura < 80:
    c3.error("⛔ COBERTURA CRÍTICA")
elif cobertura < 90:
    c3.warning("⚠️ COBERTURA MEDIA")
else:
    c3.success("✅ OPERACIÓN ESTABLE")

st.markdown("---")

# === LÓGICA DE VISTAS ===

if fecha_seleccionada < date.today():
    st.info("📜 Histórico (Solo Lectura)")
    st.dataframe(df, use_container_width=True)

elif fecha_seleccionada > date.today():
    st.info("🔮 Planeación Futura")
    st.dataframe(df[df["Incidencia"] != "Ninguna"], use_container_width=True)
    
    st.markdown("### 🏖️ Programar Vacaciones")
    with st.form("form_futuro"):
        c_f1, c_f2 = st.columns(2)
        emp_fut = c_f1.selectbox("Empleado", df[df["Incidencia"] == "Ninguna"]["Nombre"])
        tipo_fut = c_f2.selectbox("Tipo", ["Vacaciones", "Permiso"])
        
        impacto = ((presentes - 1) / total_personal) * 100
        st.caption(f"Si apruebas, la cobertura baja a: {impacto:.1f}%")
        
        if st.form_submit_button("Agendar"):
            if impacto < 80:
                st.error("❌ Riesgo operativo alto.")
            else:
                st.success(f"✅ Vacaciones agendadas para {emp_fut}")

else:
    # --- HOY (TIEMPO REAL) ---
    st.subheader("⚡ Gestión en Tiempo Real (HOY)")
    
    # Tabla editable
    edited_df = st.data_editor(
        df,
        column_config={
            "Estado": st.column_config.SelectboxColumn(
                "Estatus",
                options=["🟢 Presente", "🟡 Retardo", "🔴 Ausente", "✅ Permiso"],
                required=True,
            )
        },
        use_container_width=True,
        hide_index=True,
        key=f"editor_{st.session_state.world_seed}" # Clave dinámica para resetear si cambia escenario
    )

    st.markdown("### 🚨 Panel de Acción")
    with st.container():
        c_a1, c_a2, c_a3 = st.columns(3)
        emp_hoy = c_a1.selectbox("Empleado", df["Nombre"].unique())
        accion = c_a2.selectbox("Acción", ["Salida Temprano", "Justificar Falta"])
        if c_a3.button("Aplicar"):
            if "Salida" in accion:
                 nueva_cob = ((presentes - 1) / total_personal) * 100
                 if nueva_cob < 80:
                     st.toast("⛔ DENEGADO por cobertura", icon="🚫")
                 else:
                     st.toast("✅ AUTORIZADO", icon="📧")
                     st.balloons()
            else:
                 st.toast("✅ JUSTIFICADO", icon="💾")