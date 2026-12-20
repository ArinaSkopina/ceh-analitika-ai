import html
import uuid

import pandas as pd
import plotly.graph_objects as go
import requests
import streamlit as st


# Настройки страницы
st.set_page_config(
    page_title="ЦехАналитика AI",
    page_icon="🏭",
    layout="wide",
    initial_sidebar_state="expanded",
)

DEFAULT_API_URL = "https://undaunted-fidgety-stature.ngrok-free.dev"


def get_backend_settings():
    """Читает параметры Backend из Streamlit Secrets."""
    try:
        secrets = st.secrets
        api_url = secrets.get("BACKEND_URL", DEFAULT_API_URL).rstrip("/")
        username = secrets.get("BACKEND_USERNAME", "hackgirls")
        password = secrets.get("BACKEND_PASSWORD", "")
    except (FileNotFoundError, RuntimeError):
        api_url, username, password = DEFAULT_API_URL, "hackgirls", ""
    return api_url, username, password


@st.cache_data(ttl=30, show_spinner=False)
def fetch_endpoint(api_url, username, password, endpoint):
    response = requests.get(
        f"{api_url}{endpoint}",
        auth=(username, password) if password else None,
        headers={"ngrok-skip-browser-warning": "true"},
        timeout=30,
    )
    response.raise_for_status()
    return response.json()


def ask_backend_assistant(message, session_id):
    """Отправляет вопрос в LLM через FastAPI Backend."""
    api_url, username, password = get_backend_settings()
    response = requests.post(
        f"{api_url}/assistant/chat",
        json={"message": message, "session_id": session_id},
        auth=(username, password) if password else None,
        headers={"ngrok-skip-browser-warning": "true"},
        timeout=(10, 240),
    )
    response.raise_for_status()
    payload = response.json()
    answer = payload.get("answer")

    if not isinstance(answer, str) or not answer.strip():
        raise ValueError("Backend вернул пустой ответ ассистента.")

    return answer


def load_api_data():
    api_url, username, password = get_backend_settings()
    endpoints = {
        "production": "/analytics/production",
        "defects": "/analytics/defects",
        "equipment": "/analytics/equipment",
        "factory": "/factory/summary",
        "quality": "/data-quality/issues",
    }
    result, errors = {}, {}
    for key, endpoint in endpoints.items():
        try:
            result[key] = fetch_endpoint(api_url, username, password, endpoint)
        except requests.RequestException as exc:
            errors[key] = str(exc)
        except (ValueError, TypeError) as exc:
            errors[key] = f"Некорректный ответ API: {exc}"
    return result, errors


st.markdown(
    """
    <style>
    .stApp { background-color: var(--background-color); }
    header[data-testid="stHeader"] { background: transparent; }
    .block-container { padding-top: 2rem; padding-bottom: 2rem; }
    [data-testid="stSidebar"] { display: none; }
    [data-testid="collapsedControl"] { display: none; }
    h1, h2, h3, h4 { color: var(--text-color); }
    .metric-card {
        background: var(--secondary-background-color);
        color: var(--text-color);
        padding: 18px 14px;
        border-radius: 14px;
        border: 1px solid rgba(128, 128, 128, 0.25);
        box-shadow: 0 3px 10px rgba(40, 50, 100, 0.05);
        min-height: 110px;
        box-sizing: border-box;
        overflow: hidden;
    }
    .metric-title { color: var(--text-color); opacity: .68; font-size: 13px; }
    .metric-value { color: var(--text-color); font-size: 20px; font-weight: bold; margin-top: 14px; }
    .recommendation-card {
        background: var(--secondary-background-color);
        padding: 20px;
        border-radius: 14px;
        border: 1px solid rgba(128, 128, 128, 0.25);
        color: var(--text-color);
        min-height: 150px;
    }
    .chat-title { color: var(--text-color); font-size: 25px; font-weight: 700; margin-bottom: 18px; }
    div[data-testid="stForm"] {
        background: var(--secondary-background-color);
        padding: 12px;
        border: 1px solid rgba(128, 128, 128, 0.25);
        border-radius: 14px;
    }
    
div[data-testid="stFormSubmitButton"] button {
    background-color: #6758E8 !important;
    color: #FFFFFF !important;
    border: 1px solid #6758E8 !important;
    border-radius: 9px !important;
    min-height: 42px !important;
    font-weight: 600 !important;
    transition: all 0.2s ease;
}

div[data-testid="stFormSubmitButton"] button p {
    color: #FFFFFF !important;
}

div[data-testid="stFormSubmitButton"] button:hover {
    background-color: #5142D0 !important;
    border-color: #5142D0 !important;
}
    div[data-testid="stTextInput"] input { border-radius: 9px; }
    </style>
    """,
    unsafe_allow_html=True,
)


# Загрузка данных
st.title("Аналитика производственного цеха")
st.caption("Данные поступают из FastAPI Backend. Демонстрационные наборы помечены отдельно.")
st.divider()

with st.spinner("Загружаю аналитику из Backend..."):
    api_data, api_errors = load_api_data()

if api_errors:
    st.error("Не удалось получить часть данных из Backend.")
    for key, message in api_errors.items():
        st.caption(f"{key}: {message}")
    st.info("Проверьте, что FastAPI и ngrok запущены, а BACKEND_URL и учётные данные заданы в Streamlit Secrets.")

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
        (
            "Простой",
            "Не подтверждён"
            if equipment_data and equipment_data.get("downtime_percent") is None
            else "См. данные оборудования",
        ),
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
            x_values = [f"Смена {row['shift']}" for row in shifts]
            fig = go.Figure()
            fig.add_trace(
                go.Scatter(
                    x=x_values,
                    y=frame["plan_tons"],
                    name="План",
                    mode="lines+markers",
                    line=dict(color="#AAB1D0", dash="dash"),
                )
            )
            fig.add_trace(
                go.Scatter(
                    x=x_values,
                    y=frame["actual_tons"],
                    name="Факт",
                    mode="lines+markers",
                    line=dict(color="#6659E8", width=3),
                    fill="tozeroy",
                    fillcolor="rgba(102,89,232,0.10)",
                )
            )
            fig.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                height=320,
                margin=dict(l=20, r=15, t=15, b=15),
                legend=dict(orientation="h", y=-0.25),
                yaxis_title="Тонны",
            )
            fig.update_xaxes(showgrid=False)
            st.plotly_chart(fig, use_container_width=True, theme="streamlit")
        else:
            st.info("Backend не вернул данные по сменам.")

    with right:
        st.markdown("### Структура дефектов")
        if defect_data and defect_data.get("defects"):
            defect_rows = defect_data["defects"]
            df_defects = pd.DataFrame(defect_rows)
            fig2 = go.Figure(
                go.Bar(
                    x=df_defects["name"],
                    y=df_defects["count"],
                    marker_color=["#8CA9F5", "#7163E8", "#A9B8F5", "#8FA3D8"],
                    text=df_defects["count"],
                    textposition="outside",
                )
            )
            fig2.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                height=320,
                margin=dict(l=15, r=15, t=25, b=15),
                showlegend=False,
                yaxis_title=f"Количество ({defect_data.get('unit', 'ед.')})",
            )
            fig2.update_xaxes(showgrid=False)
            st.plotly_chart(fig2, use_container_width=True, theme="streamlit")
            if defect_data.get("data_type") == "synthetic":
                st.caption("Распределение дефектов синтетическое, в условных единицах.")
        else:
            st.info("Данные о дефектах пока недоступны.")

    st.divider()
    st.markdown("### Смены по производственным показателям")
    if shifts:
        table = pd.DataFrame(
            [
                {
                    "Смена": row["shift"],
                    "План, т": row["plan_tons"],
                    "Факт, т": row["actual_tons"],
                    "Выполнение, %": row["completion_percent"],
                    "Отклонение, т": row["deviation_tons"],
                    "Брак, %": row.get("defect_percent"),
                    "КИС, %": row.get("kis_percent"),
                    "Тип данных": row.get("data_type", production_data.get("data_type", "не указан")),
                }
                for row in shifts
            ]
        )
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


# Оборудование и качество исходных данных
if equipment_data:
    with st.expander("Состояние данных об оборудовании"):
        st.write(f"Доступное время в сутки: {equipment_data.get('available_hours_per_day', 'не указано')} ч")
        st.write(f"Фактическое время работы: {equipment_data.get('actual_work_hours_per_day', 'не указано')} ч")
        st.write(equipment_data.get("downtime_source_text", "Источник не содержит пояснения о простоях."))
        st.caption("Простой не рассчитывается как нулевой, поскольку исходное значение не подтверждено.")

quality_data = api_data.get("quality")
if quality_data:
    with st.expander("Качество исходных данных"):
        issues = quality_data.get("issues", []) if isinstance(quality_data, dict) else quality_data
        if isinstance(issues, list):
            warnings = []
            info_items = []
            for issue in issues:
                if isinstance(issue, dict):
                    severity = str(issue.get("severity", "info")).lower()
                    description = issue.get("description", str(issue))
                    if severity == "warning":
                        warnings.append(description)
                    else:
                        info_items.append(description)
                else:
                    info_items.append(str(issue))

            if warnings:
                st.markdown("**Требует уточнения**")
                for description in warnings:
                    st.warning(description, icon="⚠️")

            if info_items:
                st.markdown("**Ограничения исходных данных**")
                for description in info_items:
                    st.info(description, icon="ℹ️")

            st.caption(
                "Замечания относятся к исходной сводке. Демонстрационные наборы "
                "истории производства и распределения дефектов помечены отдельно как синтетические."
            )


st.divider()
st.markdown('<div class="chat-title">Чат с ассистентом</div>', unsafe_allow_html=True)

if "messages" not in st.session_state:
    st.session_state.messages = []

if "assistant_session_id" not in st.session_state:
    st.session_state.assistant_session_id = uuid.uuid4().hex

chat_history = st.container(height=300, border=True)
with chat_history:
    if not st.session_state.messages:
        st.markdown(
            "Здравствуйте! Я помогу проанализировать производственные показатели цеха. "
            "Задайте вопрос о выпуске продукции, браке или оборудовании."
        )
    else:
        for message in st.session_state.messages:
            with st.chat_message(message["role"]):
                st.write(message["content"])


def record_question(question):
    st.session_state.messages.append({"role": "user", "content": question})

    try:
        with st.spinner("Ассистент анализирует данные..."):
            answer = ask_backend_assistant(
                question,
                st.session_state.assistant_session_id,
            )
    except requests.Timeout:
        answer = (
            "Запрос выполнялся слишком долго и был прерван по тайм-ауту. "
            "Попробуйте отправить вопрос ещё раз."
        )
    except requests.HTTPError as exc:
        status_code = exc.response.status_code if exc.response is not None else "неизвестен"
        if status_code == 401:
            answer = "Backend отклонил авторизацию. Проверьте BACKEND_USERNAME и BACKEND_PASSWORD в Streamlit Secrets."
        elif status_code == 404:
            answer = "Backend не нашёл endpoint /assistant/chat. Проверьте адрес Backend и его версию."
        else:
            answer = f"Backend вернул HTTP {status_code}. Проверьте работу FastAPI и ngrok."
    except requests.RequestException as exc:
        answer = (
            "Не удалось подключиться к Backend. Проверьте, что FastAPI и ngrok запущены. "
            f"Тип ошибки: {type(exc).__name__}."
        )
    except (ValueError, TypeError):
        answer = "Backend вернул ответ в неожиданном формате. Проверьте endpoint /assistant/chat."

    st.session_state.messages.append({"role": "assistant", "content": answer})


with st.form("chat_form", clear_on_submit=True):
    question = st.text_input(
        "Ваш вопрос",
        placeholder="Введите вопрос о производстве...",
        label_visibility="collapsed",
    )
    send = st.form_submit_button("Отправить", use_container_width=True)

if send and question.strip():
    record_question(question.strip())
    st.rerun()

st.write("")
st.markdown("**Попробуйте спросить:**")
quick_questions = [
    "Покажи смену с наибольшим отставанием",
    "Выведи топ-3 станка по браку",
    "Сравни с прошлой неделей",
    "Покажи простои дольше 30 минут",
]
quick_cols = st.columns(4, gap="small")
for index, quick_question in enumerate(quick_questions):
    with quick_cols[index]:
        if st.button(quick_question, key=f"quick_question_{index}", use_container_width=True):
            record_question(quick_question)
            st.rerun()
