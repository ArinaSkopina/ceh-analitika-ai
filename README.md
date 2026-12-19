# ЦехАналитика AI — Frontend с подключением к FastAPI

## Запуск локально
```bash
pip install -r requirements.txt
streamlit run main.py
```

## Streamlit Cloud Secrets
В настройках приложения Streamlit Cloud добавьте:
```toml
BACKEND_URL = "https://ВАШ-ACTUAL-NGROK-DOMAIN"
BACKEND_USERNAME = "hackgirls"
BACKEND_PASSWORD = "ВАШ_НОВЫЙ_ПАРОЛЬ"
```

Не коммитьте пароль в GitHub и не вставляйте его в main.py.

## Важно
- Backend должен быть запущен через uvicorn.
- ngrok должен быть запущен и вести на порт 8000.
- Для текущего Backend ожидаются endpoints:
  `/analytics/production`, `/analytics/defects`, `/analytics/equipment`,
  `/factory/summary`, `/data-quality/issues`.
- Если ngrok URL изменится, обновите `BACKEND_URL` в Secrets.
- Дашборд показывает синтетические исторические данные с соответствующей пометкой.
- Чат намеренно оставлен без заглушечных ответов до согласования интеграции с LLM-разработчиком.
