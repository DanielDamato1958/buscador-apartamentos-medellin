import streamlit as st
import pandas as pd

st.set_page_config(page_title="Buscador de Apartamentos en Medellín", layout="wide")

st.markdown("""
<style>
.header-title { font-size:28px !important; font-weight:700 !important; color: #0f172a; }
.lead { color: #475569; font-size:14px; margin-bottom: 10px; }
.card { border-radius: 12px; padding: 12px; background: #ffffff; box-shadow: 0 1px 3px rgba(15,23,42,0.06); }
</style>
""", unsafe_allow_html=True)

@st.cache_data
def load_data(path="apartamentos_medellin.csv"):
    return pd.read_csv(path)

df = load_data()

col1, col2 = st.columns([0.85, 0.15])
with col1:
    st.markdown('<div class="header-title">🔎 Buscador de Apartamentos en Medellín</div>', unsafe_allow_html=True)
    st.markdown('<div class="lead">Filtra por barrio, precio, área, habitaciones y antigüedad. Datos de ejemplo — reemplácelos por tus datos reales cuando quieras.</div>', unsafe_allow_html=True)
with col2:
    st.write("")

with st.sidebar:
    st.header("Filtros")
    barrios = sorted(df["barrio"].unique())
    sel_barrios = st.multiselect("Barrios", options=barrios, default=barrios[:3])
    min_price, max_price = int(df["precio_usd"].min()), int(df["precio_usd"].max())
    price_range = st.slider("Precio (USD)", min_value=min_price, max_value=max_price, value=(int(min_price*0.9), int(max_price*1.0)))
    min_area, max_area = int(df["area_m2"].min()), int(df["area_m2"].max())
    area_range = st.slider("Área (m²)", min_value=min_area, max_value=max_area, value=(min_area, max_area))
    habitaciones = sorted(df["habitaciones"].unique())
    sel_habitaciones = st.multiselect("Habitaciones", options=habitaciones, default=habitaciones)
    antiguedad = ["Menor a 1 año", "1 a 8 años", "9 a 15 años", "16 a 30 años", "Más de 30 años"]
    sel_antig = st.multiselect("Antigüedad", options=antiguedad, default=antiguedad)
    st.markdown("---")
    if st.button("Restablecer filtros"):
        st.experimental_rerun()

mask = (
    df["barrio"].isin(sel_barrios) &
    df["precio_usd"].between(price_range[0], price_range[1]) &
    df["area_m2"].between(area_range[0], area_range[1]) &
    df["habitaciones"].isin(sel_habitaciones) &
    df["antiguedad"].isin(sel_antig)
)
df_filtered = df[mask].copy().reset_index(drop=True)

st.markdown(f"### Resultados ({len(df_filtered)})")

left, right = st.columns([1.2, 0.8])
with left:
    if len(df_filtered) == 0:
        st.info("No hay resultados con esos filtros. Intenta ajustar los parámetros.")
    else:
        for idx, row in df_filtered.iterrows():
            html = f'<div class="card"><b>{row["titulo"]}</b> — <small>{row["barrio"]}</small><br>' \
                   f'<small>USD {int(row["precio_usd"]):,} • {int(row["area_m2"])} m² • {int(row["habitaciones"])} hab • {row["antiguedad"]}</small><br>' \
                   f'<small>{row["descripcion"]}</small><br>' \
                   f'<small>Contacto: {row["contacto"]}</small></div>'
            st.markdown(html, unsafe_allow_html=True)
            st.markdown("---")
with right:
    st.markdown("### Mapa")
    if len(df_filtered) == 0:
        st.write("Mapa vacío.")
    else:
        st.map(df_filtered.rename(columns={"lat":"latitude","lon":"longitude"})[["latitude","longitude"]])

st.markdown("---")
st.markdown("**Nota:** Prototipo con datos simulados. Para usar tus datos reales, sube un CSV con columnas: id,titulo,barrio,precio_usd,area_m2,precio_m2_usd,habitaciones,antiguedad,lat,lon,contacto,descripcion.")

st.sidebar.download_button("Descargar resultados (CSV)", df_filtered.to_csv(index=False).encode("utf-8"), file_name="resultados_filtrados.csv", mime="text/csv")
