import streamlit as st
import numpy as np
import plotly.graph_objects as go
from spring_generator import generate_spring_mesh, export_to_stl
import os

st.set_page_config(page_title="Генератор пружин", layout="wide")
st.title("🔧 Параметрическое моделирование пружины сжатия")

st.sidebar.header("⚙️ Параметры пружины")

D = st.sidebar.slider("Средний диаметр D (мм)", 5.0, 100.0, 20.0, 1.0)
d = st.sidebar.slider("Диаметр проволоки d (мм)", 0.5, 10.0, 2.0, 0.1)
n = st.sidebar.slider("Количество витков n", 1, 50, 8, 1)
p = st.sidebar.slider("Шаг витка p (мм)", 1.0, 20.0, 5.0, 0.5)

rho = 7850   # кг/м³ — плотность стали
G = 78500    # МПа — модуль сдвига стали

if st.sidebar.button("🚀 Сгенерировать пружину"):
    with st.spinner("⏳ Генерация 3D-модели..."):
        vertices, faces = generate_spring_mesh(D, d, n, p, resolution_t=200, resolution_phi=12)

    # Инженерные расчеты
    L = n * np.sqrt((np.pi * D)**2 + p**2)  # мм
    V = np.pi * (d/2)**2 * L / 1e9          # м³
    mass = rho * V * 1000                   # граммы
    k = (G * d**4) / (8 * D**3 * n)         # Н/мм

    st.subheader("📊 Результаты расчетов")
    col1, col2, col3 = st.columns(3)
    col1.metric("📏 Длина проволоки", f"{L:.1f} мм")
    col2.metric("⚖️ Масса", f"{mass:.2f} г")
    col3.metric("⚙️ Жесткость", f"{k:.3f} Н/мм")

    st.subheader("🖥 3D-Модель пружины")
    fig = go.Figure(data=[
        go.Mesh3d(
            x=vertices[:, 0],
            y=vertices[:, 1],
            z=vertices[:, 2],
            i=faces[:, 0],
            j=faces[:, 1],
            k=faces[:, 2],
            color='lightblue',
            opacity=0.8,
            flatshading=True
        )
    ])
    fig.update_layout(
        scene=dict(aspectmode='data'),
        height=700,
        margin=dict(l=0, r=0, t=0, b=0)
    )
    st.plotly_chart(fig, use_container_width=True)

    # Экспорт во временный STL-файл
    temp_file = "temp_spring.stl"
    export_to_stl(vertices, faces, temp_file)

    with open(temp_file, "rb") as file:
        st.download_button(
            label="💾 Скачать STL-модель",
            data=file.read(),
            file_name=f"spring_D{D}_d{d}_n{n}_p{p}.stl",
            mime="application/octet-stream"
        )

    # Очистка временного файла после скачивания не гарантируется — можно добавить автоматическую очистку при перезапуске
