import streamlit as st
import datetime

# Configuration
st.set_page_config(
    page_title="Calculadora CETES",
    page_icon="📈",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# Custom CSS for better aesthetics
st.markdown("""
<style>
    /* Styling to make the metrics pop out */
    div[data-testid="metric-container"] {
        background-color: rgba(28, 131, 225, 0.1);
        border: 1px solid rgba(28, 131, 225, 0.2);
        padding: 5% 5% 5% 10%;
        border-radius: 5px;
        box-shadow: 0 0.15rem 1.75rem 0 rgba(0, 0, 0, 0.05);
    }
    
    .note-box {
        background-color: rgba(3, 169, 244, 0.1);
        border-left: 5px solid #03a9f4;
        padding: 1rem;
        border-radius: 0.25rem;
        margin-bottom: 2rem;
    }
</style>
""", unsafe_allow_html=True)

# Title and header
st.title("📈 Calculadora de Precio de CETES")
st.markdown("---")

# Technical Note
st.markdown("""
<div class="note-box">
    <strong>Nota Técnica:</strong> Los <b>CETES</b> (Certificados de la Tesorería de la Federación) son instrumentos de deuda gubernamental que <b>no pagan intereses periódicos</b> (no tienen cupones). Su naturaleza es la de un bono cupón cero que se vende con descuento respecto a su valor nominal. Su principal identificador en el mercado financiero es su <b>fecha de vencimiento</b>.
</div>
""", unsafe_allow_html=True)

# Constants
VN = 10.00
DAYS_IN_YEAR = 360

# Main logic
st.subheader("🗓️ 1. Fechas del Instrumento")
col1, col2 = st.columns(2)
with col1:
    settlement_date = st.date_input("Fecha de Liquidación", value=datetime.date.today())
with col2:
    # Defaulting to 28-day CETES
    maturity_date = st.date_input("Fecha de Vencimiento", value=datetime.date.today() + datetime.timedelta(days=28))

if maturity_date <= settlement_date:
    st.error("⚠️ La fecha de vencimiento debe ser posterior a la fecha de liquidación.")
    st.stop()

# Calculate days to maturity (t)
t = (maturity_date - settlement_date).days
st.info(f"**Días al Vencimiento (t):** {t} días")

st.markdown("---")
st.subheader("⚙️ 2. Método de Cálculo")
calc_method = st.radio(
    "Calcular utilizando la variable conocida:", 
    ["Tasa de Rendimiento (r)", "Tasa de Descuento (b)", "Precio de Compra (P)"], 
    horizontal=True
)

st.markdown("---")
st.subheader("📊 3. Parámetros y Resultados")

# Variables for results
p = 0.0
r = 0.0
b = 0.0

# Using a container for nicely formatting inputs
with st.container():
    if calc_method == "Tasa de Rendimiento (r)":
        r_input = st.number_input("Tasa de Rendimiento Anualizada (%)", min_value=0.0, value=11.0, step=0.01, format="%.4f")
        r = r_input / 100.0  # Convert percentage to decimal
        
        # Formulas from SHCP / Banxico
        p = VN / (1 + (r * t) / DAYS_IN_YEAR)
        b = r / (1 + (r * t) / DAYS_IN_YEAR)
        
    elif calc_method == "Tasa de Descuento (b)":
        b_input = st.number_input("Tasa de Descuento Anualizada (%)", min_value=0.0, value=10.5, step=0.01, format="%.4f")
        b = b_input / 100.0  # Convert percentage to decimal
        
        # Formulas from SHCP / Banxico
        p = VN * (1 - (b * t) / DAYS_IN_YEAR)
        
        # Avoid division by zero if discount is too large (unrealistic for CETES, but mathematically sound)
        divisor = 1 - (b * t) / DAYS_IN_YEAR
        if divisor == 0:
            st.error("Tasa de descuento inválida para el plazo especificado (produce división por cero).")
            st.stop()
        r = b / divisor
        
    else:  # "Precio de Compra (P)"
        p_input = st.number_input("Precio de Compra (P) en MXN", min_value=0.1, max_value=float(VN), value=9.88, step=0.01, format="%.7f")
        p = float(p_input)
        
        if t == 0:
            st.error("El plazo no puede ser cero para calcular las tasas a partir del precio.")
            st.stop()
            
        # Reverse formulas from SHCP / Banxico to calculate rates from P
        r = ((VN / p) - 1) * (DAYS_IN_YEAR / t)
        b = (1 - (p / VN)) * (DAYS_IN_YEAR / t)

# Rounding according to technical specifications
p_rounded = round(p, 7)
r_rounded = round(r * 100, 4)
b_rounded = round(b * 100, 4)

# Display Results
st.markdown("##### Resultados Finales Calculados")
res_col1, res_col2, res_col3 = st.columns(3)

with res_col1:
    st.metric(label="Precio (P)", value=f"${p_rounded:,.7f}")
    
with res_col2:
    st.metric(label="Rendimiento Equiv. (r)", value=f"{r_rounded:,.4f}%")
    
with res_col3:
    st.metric(label="Descuento Equiv. (b)", value=f"{b_rounded:,.4f}%")

st.markdown("---")
st.caption(f"Los cálculos se realizaron con la convención de mercado de base {DAYS_IN_YEAR} días y Valor Nominal = ${VN:,.2f} MXN, respetando las metodologías de Banco de México.")

# Footer
st.markdown("<br>", unsafe_allow_html=True)
st.markdown(
    "<div style='text-align: center; color: gray;'>"
    "<small>Elaborated by: <a href='https://www.linkedin.com/in/yeshuahdz' target='_blank'>Yeshua Hernández</a></small>"
    "</div>", 
    unsafe_allow_html=True
)
