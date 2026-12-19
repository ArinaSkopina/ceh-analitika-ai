import html
import os

import pandas as pd
import plotly.graph_objects as go
import requests
import streamlit as st

st.set_page_config(
    page_title="ЦехАналитика AI",
    page_icon="🏭",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Backend settings: configure these in Streamlit Cloud -> App settings -> Secrets.
DEFAULT_API_URL = "https://undaunted-fidgety-stature.ngrok-free.dev"


def get_backend_settings():
    api_url = st.secrets.get("BACKEND_URL", DEFAULT_API_URL).rstrip("/")
    username = st.secrets.get("BACKEND_USERNAME", "hackgirls")
    password = st.secrets.get("BACKEND_PASSWORD", "")
    return api_url, username, password


@st.cache_data(ttl=30, show_spinner=False)
def fetch_endpoint(api_url, username, password, endpoint):
    response = requests.get(
        f"{api_url}{endpoint}",
        auth=(username, password) if password else None,
        timeout=20,
    )
    response.raise_for_status()
    return response.json()


def load_api_data():
    api_url, username, password = get_backend_settings()
    result = {}
    endpoints = {
        "production": "/analytics/production",
        "defects": "/analytics/defects",
        "equipment": "/analytics/equipment",
        "factory": "/factory/summary",
        "quality": "/data-quality/issues",
    }
    errors = {}
    for key, endpoint in endpoints.items():
        try:
            result[key] = fetch_endpoint(api_url, username, password, endpoint)
        except requests.RequestException as exc:
            errors[key] = str(exc)
        except (ValueError, TypeError) as exc:
            errors[key] = f"Некорректный ответ API: {exc}"
    return result, errors


st.markdown("""
<style>
.stApp { background-color: var(--background-color); }
header[data-testid="stHeader"] { background: transparent; }
.block-container { padding-top: 2rem; padding-bottom: 2rem; }
[data-testid="stSidebar"] { background-color: var(--background-color); }
[data-testid="stSidebar"] * { color: var(--text-color); }
h1, h2, h3, h4 { color: var(--text-color); }
.metric-card {
    background: var(--secondary-background-color); color: var(--text-color);
    padding: 18px 14px; border-radius: 14px;
    border: 1px solid rgba(128,128,128,.25); min-height: 110px;
    box-sizing: border-box; overflow: hidden;
}
.metric-title { color: var(--text-color); opacity: .68; font-size: 13px; }
.metric-value { color: var(--text-color); font-size: 21px; font-weight: bold; margin-top: 14px; }
</style>
""", unsafe_allow_html=True)

with st.sidebar:
    st.title("ЦехАналитика AI")
    st.caption("BI-ассистент")
    st.divider()
    st.markdown("### 💬 Чат")
    st.markdown("### 📊 Дашборд")
    st.markdown("### 📄 Отчёты")
    st.markdown("### ⚙️ Настройки")
    st.divider()
    if st.button("Обновить данные", use_container_width=True):
        fetch_endpoint.clear()
        st.rerun()

st.title("Аналитика производственного цеха")
st.caption("Данные поступают из FastAPI Backend. Демонстрационные наборы помечены отдельно.")
st.divider()

with st.spinner("Загружаю аналитику из Backend..."):
    api_data, api_errors = load_api_data()

if api_errors:
    st.error("Не удалось получить часть данных из Backend.")
    for key, message in api_errors.items():
        st.caption(f"{key}: {message}")
    st.info("Проверьте, что FastAPI и ngrok запущены, а BACKEND_URL и учётные данные заданы в Secrets Streamlit.")

production_data = api_data.get("production")
defect_data = api_data.get("defects")
equipment_data = api_data.get("equipment")

if production_data:
    shifts = production_data.get("shifts", [])
    total_fact = production_data.get("total_actual_tons")
    total_plan = production_data.get("total_plan_tons")
    completion = production_data.get("completion_percent")
    synthetic = production_data.get("data_type") == "synthetic"

    metrics = [
        ("Фактический выпуск", f"{total_fact:g} т" if total_fact is not None else "Нет данных"),
        ("План выпуска", f"{total_plan:g} т" if total_plan is not None else "Нет данных"),
        ("Выполнение плана", f"{completion:g}%" if completion is not None else "Нет данных"),
        ("Простой", "Не подтверждён" if equipment_data and equipment_data.get("downtime_percent") is None else "См. данные оборудования"),
    ]
    cols = st.columns(4, gap="medium")
    for col, (name, value) in zip(cols, metrics):
        with col:
            st.markdown(
                f'<div class="metric-card"><div class="metric-title">{html.escape(name)}</div>'
                f'<div class="metric-value">{html.escape(value)}</div></div>',
                unsafe_allow_html=True,
            )
    if synthetic:
        st.caption("Исторические данные производства синтетические и используются для демонстрации.")
    st.write("")

    left, right = st.columns(2, gap="large")
    with left:
        st.markdown("### Выпуск по сменам")
        if shifts:
            frame = pd.DataFrame(shifts)
            x = [f"Смена {row['shift']}" for row in shifts]
            fig = go.Figure()
            fig.add_trace(go.Scatter(x=x, y=frame["plan_tons"], name="План", mode="lines+markers",
                                     line=dict(color="#AAB1D0", dash="dash")))
            fig.add_trace(go.Scatter(x=x, y=frame["actual_tons"], name="Факт", mode="lines+markers",
                                     line=dict(color="#6659E8", width=3), fill="tozeroy",
                                     fillcolor="rgba(102,89,232,0.10)"))
            fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                              height=320, margin=dict(l=20,r=15,t=15,b=15),
                              legend=dict(orientation="h", y=-0.25), yaxis_title="Тонны")
            fig.update_xaxes(showgrid=False)
            st.plotly_chart(fig, use_container_width=True, theme="streamlit")
        else:
            st.info("Backend не вернул данные по сменам.")
    with right:
        st.markdown("### Структура дефектов")
        if defect_data and defect_data.get("defects"):
            defect_rows = defect_data["defects"]
            df_defects = pd.DataFrame(defect_rows)
            fig2 = go.Figure(go.Bar(
                x=df_defects["name"], y=df_defects["count"],
                marker_color=["#8CA9F5", "#7163E8", "#A9B8F5", "#8FA3D8"],
                text=df_defects["count"], textposition="outside",
            ))
            fig2.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                               height=320, margin=dict(l=15,r=15,t=25,b=15),
                               showlegend=False, yaxis_title=f"Количество ({defect_data.get('unit','ед.')})")
            fig2.update_xaxes(showgrid=False)
            st.plotly_chart(fig2, use_container_width=True, theme="streamlit")
            if defect_data.get("data_type") == "synthetic":
                st.caption("Распределение дефектов синтетическое, в условных единицах.")
        else:
            st.info("Данные о дефектах пока недоступны.")

    st.divider()
    st.markdown("### Смены по производственным показателям")
    if shifts:
        table = pd.DataFrame([{
            "Смена": row["shift"],
            "План, т": row["plan_tons"],
            "Факт, т": row["actual_tons"],
            "Выполнение, %": row["completion_percent"],
            "Отклонение, т": row["deviation_tons"],
            "Брак, %": row.get("defect_percent"),
            "КИС, %": row.get("kis_percent"),
            "Тип данных": row.get("data_type", production_data.get("data_type", "не указан")),
        } for row in shifts])
        st.dataframe(table, use_container_width=True, hide_index=True)
    st.markdown("### Выводы и рекомендации")
    if shifts:
        worst = min(shifts, key=lambda row: row["completion_percent"])
        st.write(
            f"Наименьшее выполнение плана зафиксировано в смене {worst['shift']}: "
            f"{worst['completion_percent']}% (отклонение {worst['deviation_tons']} т)."
        )
        st.write("Для поиска причин отклонения нужны журналы событий, простоев и данные по загрузке оборудования.")
else:
    st.warning("Нет данных аналитики производства. Дашборд появится после восстановления связи с Backend.")

if equipment_data:
    with st.expander("Состояние данных об оборудовании"):
        st.write(f"Доступное время в сутки: {equipment_data.get('available_hours_per_day', 'не указано')} ч")
        st.write(f"Фактическое время работы: {equipment_data.get('actual_work_hours_per_day', 'не указано')} ч")
        st.write(equipment_data.get("downtime_source_text", "Источник не содержит пояснения о простоях."))
        st.caption("Простой не рассчитывается как нулевой, поскольку исходное значение не подтверждено.")

quality_data = api_data.get("quality")

if quality_data:
    with st.expander("Замечания к качеству исходных данных"):
        issues = quality_data.get("issues", []) if isinstance(quality_data, dict) else quality_data

        if isinstance(issues, list):
            for issue in issues:
                if isinstance(issue, dict):
                    severity = issue.get("severity", "info")
                    field = issue.get("field", "")
                    description = issue.get("description", str(issue))

                    st.write(f"**[{severity.upper()}]** {description}")
                    if field:
                        st.caption(f"Поле: `{field}`")
                else:
                    st.write(f"• {issue}")

st.divider()
st.markdown('<div style="font-size:25px;font-weight:700;margin-bottom:16px;">Чат с ассистентом</div>',
            unsafe_allow_html=True)
st.info("Интеграция LLM-чата выполняется отдельно с LLM-разработчиком. Сейчас чат не отправляет вопросы в модель и не имитирует ответы.")
st.caption("После согласования контракта LLM ↔ Backend сюда будет добавлен реальный вызов ассистента.")
