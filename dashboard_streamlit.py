import unicodedata

import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Dashboard de Ventas", layout="wide")


def normalize_col(col: str) -> str:
    txt = unicodedata.normalize("NFKD", str(col)).encode("ascii", "ignore").decode("utf-8")
    return txt.strip().lower().replace(" ", "_")


@st.cache_data
def load_data() -> tuple[pd.DataFrame, str]:
    candidates = ["Sales_Data AVdatos.csv", "Sales_Data AVdatos.xlsx", "ventas1.csv"]
    df_ = None
    src = ""
    for f in candidates:
        try:
            if f.endswith(".csv"):
                df_ = pd.read_csv(f)
            else:
                df_ = pd.read_excel(f)
            src = f
            break
        except FileNotFoundError:
            continue
    if df_ is None:
        raise FileNotFoundError("No se encontro Sales_Data AVdatos ni ventas1.csv.")

    df_.columns = [normalize_col(c) for c in df_.columns]

    required_cols = ["fecha", "categoria", "ventas", "clientes", "region"]
    missing = [c for c in required_cols if c not in df_.columns]
    if missing:
        raise ValueError(f"Faltan columnas requeridas: {missing}")

    df_["fecha"] = pd.to_datetime(df_["fecha"], errors="coerce")
    df_["ventas"] = pd.to_numeric(df_["ventas"], errors="coerce")
    df_["clientes"] = pd.to_numeric(df_["clientes"], errors="coerce")
    df_["categoria"] = df_["categoria"].astype("string")
    df_["region"] = df_["region"].astype("string")

    df_ = df_.dropna(subset=required_cols).copy()
    df_["anio"] = df_["fecha"].dt.year
    df_["mes_num"] = df_["fecha"].dt.month
    df_["mes"] = df_["fecha"].dt.month_name()

    return df_, src


st.title("Dashboard de Ventas")
st.caption("Entrega en Streamlit con dos paginas, segmentaciones, matrices y graficos requeridos.")

df, source_name = load_data()
st.sidebar.success(f"Archivo cargado: {source_name}")

page = st.sidebar.radio("Paginas", ["Pagina 1 - Barras y Matrices", "Pagina 2 - Lineas y Circulares"])


def apply_filters(base_df: pd.DataFrame, include_region: bool = False) -> pd.DataFrame:
    years = sorted(base_df["anio"].dropna().unique().tolist())
    months = sorted(base_df["mes_num"].dropna().unique().tolist())

    selected_years = st.sidebar.multiselect("Filtrar por anio", years, default=years)
    selected_months = st.sidebar.multiselect("Filtrar por mes", months, default=months)

    filtered = base_df[base_df["anio"].isin(selected_years) & base_df["mes_num"].isin(selected_months)]

    if include_region:
        regions = sorted(base_df["region"].dropna().unique().tolist())
        selected_regions = st.sidebar.multiselect("Filtrar por region", regions, default=regions)
        filtered = filtered[filtered["region"].isin(selected_regions)]

    return filtered


def show_common_kpis(data: pd.DataFrame) -> None:
    total_ventas = data["ventas"].sum()
    total_clientes = data["clientes"].sum()
    n_regiones = data["region"].nunique()

    c1, c2, c3 = st.columns(3)
    c1.metric("Total ventas", f"${total_ventas:,.0f}")
    c2.metric("Total clientes (proxy cantidad)", f"{int(total_clientes):,}")
    c3.metric("Regiones activas", n_regiones)


if page == "Pagina 1 - Barras y Matrices":
    st.subheader("Pagina 1")
    st.markdown("Segmentaciones: anio y mes. Visuales de barras, columnas y matrices.")

    filtered_df = apply_filters(df, include_region=False)
    show_common_kpis(filtered_df)

    ventas_categoria = filtered_df.groupby("categoria", as_index=False)["ventas"].sum().sort_values("ventas", ascending=False)
    ventas_clientes = filtered_df.groupby("clientes", as_index=False)["ventas"].sum().sort_values("ventas", ascending=False)
    ventas_region = filtered_df.groupby("region", as_index=False)["ventas"].sum().sort_values("ventas", ascending=False)

    st.markdown("### Matrices")
    m1, m2, m3 = st.columns(3)
    with m1:
        st.write("Total de ventas por categoria")
        st.dataframe(ventas_categoria, use_container_width=True)
    with m2:
        st.write("Total de ventas por cliente")
        st.dataframe(ventas_clientes, use_container_width=True)
    with m3:
        st.write("Total de ventas por region")
        st.dataframe(ventas_region, use_container_width=True)

    st.markdown("### Graficos")
    g1, g2 = st.columns(2)
    with g1:
        st.plotly_chart(
            px.bar(ventas_categoria, x="categoria", y="ventas", title="Total de ventas por categoria"),
            use_container_width=True,
        )
    with g2:
        st.plotly_chart(
            px.bar(ventas_clientes, x="clientes", y="ventas", title="Total de ventas por cliente"),
            use_container_width=True,
        )

    g3, g4 = st.columns(2)
    with g3:
        st.plotly_chart(
            px.bar(ventas_region, x="region", y="ventas", title="Total de ventas por region"),
            use_container_width=True,
        )
    with g4:
        qty_reg_cat = filtered_df.groupby(["region", "categoria"], as_index=False)["clientes"].sum()
        st.plotly_chart(
            px.bar(
                qty_reg_cat,
                x="region",
                y="clientes",
                color="categoria",
                barmode="group",
                title="Cantidades vendidas por region y categoria (proxy clientes)",
            ),
            use_container_width=True,
        )

    st.markdown("### Matriz de ingresos por mes, region y categoria")
    pivot = pd.pivot_table(
        filtered_df,
        index=["mes_num", "region"],
        columns="categoria",
        values="ventas",
        aggfunc="sum",
        fill_value=0,
    )
    st.dataframe(pivot, use_container_width=True)

else:
    st.subheader("Pagina 2")
    st.markdown("Segmentaciones: anio, mes y region. Visuales lineales y circulares.")

    filtered_df = apply_filters(df, include_region=True)
    show_common_kpis(filtered_df)

    ventas_categoria = filtered_df.groupby("categoria", as_index=False)["ventas"].sum().sort_values("ventas", ascending=False)
    ventas_clientes = filtered_df.groupby("clientes", as_index=False)["ventas"].sum().sort_values("ventas", ascending=False)
    ventas_region = filtered_df.groupby("region", as_index=False)["ventas"].sum().sort_values("ventas", ascending=False)

    st.markdown("### Graficos circulares")
    p1, p2, p3 = st.columns(3)
    with p1:
        st.plotly_chart(px.pie(ventas_categoria, names="categoria", values="ventas", title="% total de ventas por categoria"), use_container_width=True)
    with p2:
        st.plotly_chart(px.pie(ventas_clientes, names="clientes", values="ventas", title="% total de ventas por cliente"), use_container_width=True)
    with p3:
        st.plotly_chart(px.pie(ventas_region, names="region", values="ventas", title="% total de ventas por region"), use_container_width=True)

    st.markdown("### Graficos lineales")
    l1, l2 = st.columns(2)
    with l1:
        st.plotly_chart(px.line(ventas_categoria, x="categoria", y="ventas", markers=True, title="Lineal de total de ventas por categoria"), use_container_width=True)
    with l2:
        st.plotly_chart(px.line(ventas_clientes, x="clientes", y="ventas", markers=True, title="Lineal de total de ventas por cliente"), use_container_width=True)

    st.plotly_chart(px.line(ventas_region, x="region", y="ventas", markers=True, title="Lineal de total de ventas por region"), use_container_width=True)

    st.markdown("### Grafico circular adicional")
    st.plotly_chart(px.pie(ventas_categoria, names="categoria", values="ventas", hole=0.4, title="Porcentaje de ventas por categoria"), use_container_width=True)

    st.markdown("### Matriz de ingresos por mes, region y categoria")
    pivot = pd.pivot_table(
        filtered_df,
        index=["mes_num", "region"],
        columns="categoria",
        values="ventas",
        aggfunc="sum",
        fill_value=0,
    )
    st.dataframe(pivot, use_container_width=True)

st.markdown("---")

ventas_region_full = df.groupby("region", as_index=False)["ventas"].sum().sort_values("ventas", ascending=False)
ventas_categoria_full = df.groupby("categoria", as_index=False)["ventas"].sum().sort_values("ventas", ascending=False)
vol_categoria_full = df.groupby("categoria", as_index=False)["clientes"].sum().sort_values("clientes", ascending=False)

top_region = ventas_region_full.iloc[0]
top_cat_sales = ventas_categoria_full.iloc[0]
top_cat_volume = vol_categoria_full.iloc[0]

st.subheader("Interpretacion breve")
st.write(f"La region con mas ingresos es **{top_region['region']}** con **${top_region['ventas']:,.0f}**.")
st.write(
    f"La categoria mas vendida por ingresos es **{top_cat_sales['categoria']}** con **${top_cat_sales['ventas']:,.0f}**; "
    f"por volumen (proxy clientes), lidera **{top_cat_volume['categoria']}** con **{int(top_cat_volume['clientes']):,}** clientes."
)
st.caption("Nota: no existe una columna de producto individual, por eso se interpreta producto como categoria.")
