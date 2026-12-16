import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import html

# ==========================================
# НАСТРОЙКИ СТРАНИЦЫ
# ==========================================

st.set_page_config(
    page_title="ЦехАналитика AI",
    page_icon="🏭",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==========================================
# СТИЛИ
# ==========================================

st.markdown("""
<style>

/* Основная область автоматически использует выбранную тему Streamlit */
.stApp {
    background-color: var(--background-color);
}

header[data-testid="stHeader"] {
    background: transparent;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
}

/* Боковая панель остаётся фирменной тёмно-синей в обеих темах */
[data-testid="stSidebar"] {
    background-color: #202D50;
}

[data-testid="stSidebar"] * {
    color: #FFFFFF;
}

h1, h2, h3, h4 {
    color: var(--text-color);
}

/* Карточки показателей */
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

.metric-title {
    color: var(--text-color);
    opacity: 0.68;
    font-size: 13px;
}

.metric-value {
    color: var(--text-color);
    font-size: 18px;
    font-weight: bold;
    white-space: nowrap;
    margin-top: 14px;
}

/* Карточки выводов и рекомендаций */
.recommendation-card {
    background: var(--secondary-background-color);
    padding: 20px;
    border-radius: 14px;
    border: 1px solid rgba(128, 128, 128, 0.25);
    box-shadow: 0 3px 10px rgba(40, 50, 100, 0.05);
    color: var(--text-color);
    min-height: 220px;
}

.recommendation-card h4 {
    color: var(--text-color);
    margin-top: 0;
}

.recommendation-card p {
    color: var(--text-color);
    opacity: 0.82;
    font-size: 14px;
    line-height: 1.5;
}

/* Заголовок чата */
.chat-title {
    color: var(--text-color);
    font-size: 25px;
    font-weight: 700;
    margin-bottom: 22px;
}

/* Подписи сообщений */
.chat-label {
    color: var(--text-color);
    opacity: 0.68;
    font-size: 12px;
    font-weight: 600;
    margin: 12px 0 5px 3px;
}

/* Сообщение пользователя */
.user-bubble {
    background: color-mix(in srgb, var(--primary-color) 16%, var(--background-color));
    color: var(--text-color);
    padding: 13px 15px;
    border-radius: 14px 14px 3px 14px;
    margin-bottom: 12px;
    font-size: 14px;
    line-height: 1.5;
}

/* Ответ ассистента */
.assistant-bubble {
    background: var(--secondary-background-color);
    color: var(--text-color);
    padding: 14px 15px;
    border: 1px solid rgba(128, 128, 128, 0.25);
    border-radius: 14px 14px 14px 3px;
    margin-bottom: 14px;
    font-size: 14px;
    line-height: 1.6;
}

/* Форма ввода */
div[data-testid="stForm"] {
    background: var(--secondary-background-color);
    padding: 12px;
    border: 1px solid rgba(128, 128, 128, 0.25);
    border-radius: 14px;
}

/* Кнопка отправки */
div[data-testid="stFormSubmitButton"] button {
    background: var(--primary-color);
    color: white;
    border: none;
    border-radius: 9px;
    min-height: 42px;
}

div[data-testid="stFormSubmitButton"] button:hover {
    filter: brightness(0.92);
    color: white;
}

/* Поле текста использует цвета активной темы Streamlit */
div[data-testid="stTextInput"] input {
    border-radius: 9px;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# БОКОВОЕ МЕНЮ
# ==========================================

with st.sidebar:

    st.title("ЦехАналитика AI")
    st.caption("BI-ассистент")

    st.divider()

    st.markdown("### 💬 Чат")
    st.markdown("### 📊 Дашборд")
    st.markdown("### 📄 Отчёты")
    st.markdown("### ⚙️ Настройки")


# ==========================================
# ЗАГОЛОВОК
# ==========================================

st.title("Аналитика производственного цеха")

st.caption(
    "Задавайте вопросы на естественном языке "
    "и получайте производственную аналитику"
)

st.divider()


# ==========================================
# ТЕСТОВЫЕ ДАННЫЕ
# ==========================================

production = pd.DataFrame({
    "Смена": [
        "Смена 1",
        "Смена 2",
        "Смена 3",
        "Смена 4",
        "Смена 5"
    ],
    "План": [960, 960, 960, 960, 960],
    "Факт": [902, 691, 918, 1023, 986]
})

defects = pd.DataFrame({
    "Участок": ["Участок А", "Участок Б", "Участок В"],
    "Брак": [16, 23, 13]
})

table_data = pd.DataFrame({
    "Смена": [1, 2, 3, 4, 5],
    "Участок": ["А", "А", "А", "А", "А"],
    "План": [960, 960, 960, 960, 960],
    "Факт": [902, 691, 918, 1023, 986],
    "Отклонение": [
        "-6,0%", "-28,0%", "-4,4%", "+6,6%", "+2,7%"
    ],
    "Брак": [
        "14,9%", "16,0%", "15,7%", "16,1%", "16,2%"
    ]
})



# ==========================================
# ОСНОВНАЯ КОМПОНОВКА
# ==========================================

# ==========================================
# КАРТОЧКИ ПОКАЗАТЕЛЕЙ
# ==========================================

metric_cols = st.columns(4, gap="medium")

metrics = [
    ("Выпуск (факт)", "4 320 шт."),
    ("План", "4 708 шт."),
    ("Брак", "699 шт."),
    ("Простой", "2 ч 45 мин")
]

for index in range(4):
    with metric_cols[index]:
        name, value = metrics[index]

        card_html = f"""<div class="metric-card">
<div class="metric-title">{name}</div>
<div class="metric-value">{value}</div>
</div>"""

        st.markdown(
            card_html,
            unsafe_allow_html=True
        )

st.write("")


# ==========================================
# ГРАФИКИ
# ==========================================

chart1, chart2 = st.columns(2, gap="large")

# График выпуска
with chart1:

    st.markdown("### Выпуск по сменам")

    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=production["Смена"],
        y=production["План"],
        name="План",
        mode="lines+markers",
        line=dict(
            color="#AAB1D0",
            dash="dash"
        )
    ))

    fig.add_trace(go.Scatter(
        x=production["Смена"],
        y=production["Факт"],
        name="Факт",
        mode="lines+markers",
        line=dict(
            color="#6659E8",
            width=3
        ),
        fill="tozeroy",
        fillcolor="rgba(102,89,232,0.10)"
    ))

    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=320,
        margin=dict(l=20, r=15, t=15, b=15),
        legend=dict(
            orientation="h",
            y=-0.25
        ),
        yaxis_title="Количество, шт."
    )

    fig.update_xaxes(showgrid=False)

    st.plotly_chart(
        fig,
        use_container_width=True,
        theme="streamlit"
    )


# График брака
with chart2:

    st.markdown("### Доля брака")

    fig2 = go.Figure(go.Bar(
        x=defects["Участок"],
        y=defects["Брак"],
        marker_color=[
            "#8CA9F5",
            "#7163E8",
            "#A9B8F5"
        ],
        text=defects["Брак"].astype(str) + "%",
        textposition="outside"
    ))

    fig2.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=320,
        margin=dict(l=15, r=15, t=25, b=15),
        showlegend=False,
        yaxis_title="Брак, %"
    )

    fig2.update_xaxes(showgrid=False)

    st.plotly_chart(
        fig2,
        use_container_width=True,
        theme="streamlit"
    )


st.write("")
st.divider()


# ==========================================
# ЧАТ С АССИСТЕНТОМ
# ==========================================

st.markdown(
    '<div class="chat-title">Чат с ассистентом</div>',
    unsafe_allow_html=True
)

# Инициализация истории
if "messages" not in st.session_state:
    st.session_state.messages = []

# Окно переписки с прокруткой
chat_history = st.container(
    height=300,
    border=True
)

with chat_history:

    if not st.session_state.messages:

        st.markdown(
            """
            <div class="assistant-bubble">
                Здравствуйте! Я помогу проанализировать
                производственные показатели цеха.
                Задайте интересующий вас вопрос!
            </div>
            """,
            unsafe_allow_html=True
        )

    else:

        for message in st.session_state.messages:

            with st.chat_message(message["role"]):
                st.write(message["content"])


# ==========================================
# ДЕМОНСТРАЦИОННЫЕ ОТВЕТЫ
# ==========================================

def get_demo_answer(question):

    q = question.lower()

    if "топ-3" in q and "станк" in q:
        return (
            "Для составления рейтинга станков по браку "
            "нужны данные о количестве брака по каждому "
            "станку. В текущем наборе таких данных нет. "
            "Необходимо загрузить соответствующую таблицу."
        )

    elif "отставан" in q or "наибольш" in q:
        return (
            "Наибольшее отставание обнаружено во второй "
            "смене на участке А. Отклонение от плана "
            "составляет 28%. Рекомендуется проверить "
            "загрузку персонала и состояние оборудования."
        )

    elif "прошл" in q or "сравни" in q:
        return (
            "Для сравнения с прошлой неделей необходимо "
            "загрузить производственные показатели "
            "за предыдущий период."
        )

    elif "прост" in q:
        return (
            "Для анализа простоев необходимо получить "
            "журнал простоев с указанием оборудования, "
            "продолжительности и причин остановок."
        )

    else:
        return (
            "Запрос получен! Для полноценного анализа "
            "необходимо подключить производственные данные."
        )


# Обработка вопроса
def process_question(question):

    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    answer = get_demo_answer(question)

    st.session_state.messages.append({
        "role": "assistant",
        "content": answer
    })


# ==========================================
# ФОРМА ОТПРАВКИ
# ==========================================

with st.form("chat_form", clear_on_submit=True):

    question = st.text_input(
        "Ваш вопрос",
        placeholder="Введите вопрос о производстве...",
        label_visibility="collapsed"
    )

    send = st.form_submit_button(
        "Отправить",
        use_container_width=True
    )

if send and question.strip():
    process_question(question)
    st.rerun()


# ==========================================
# БЫСТРЫЕ ВОПРОСЫ
# ==========================================

st.write("")
st.markdown("**Попробуйте спросить:**")

quick_questions = [
    "Покажи смену с наибольшим отставанием",
    "Выведи топ-3 станка по браку",
    "Сравни с прошлой неделей",
    "Покажи простои дольше 30 минут"
]

quick_cols = st.columns(4, gap="small")

for i, q in enumerate(quick_questions):

    with quick_cols[i]:

        if st.button(
            q,
            key=f"quick_question_{i}",
            use_container_width=True
        ):
            process_question(q)
            st.rerun()
    
# ==========================================
# ТАБЛИЦА ПРОИЗВОДСТВЕННЫХ ПОКАЗАТЕЛЕЙ
# ==========================================

st.write("")

st.markdown("### Смены по участкам")

st.dataframe(
    table_data,
    use_container_width=True,
    hide_index=True,
    height=220
)

# ==========================================
# ВЫВОДЫ И РЕКОМЕНДАЦИИ
# ==========================================

st.write("")

st.markdown("### Выводы и рекомендации")

rec1, rec2, rec3 = st.columns(3)

with rec1:
    with st.container(border=True):
        st.markdown("**Основная проблема**")
        st.write(
            "Наибольшее отставание обнаружено "
            "во второй смене на участке А."
        )

with rec2:
    with st.container(border=True):
        st.markdown("**Отклонение от плана**")
        st.write(
            "Выпуск ниже планового значения на 28%."
        )

with rec3:
    with st.container(border=True):
        st.markdown("**Рекомендации**")
        st.write(
            "Проверить загрузку персонала, "
            "состояние оборудования и журнал простоев."
        )
