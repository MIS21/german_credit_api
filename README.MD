German Credit Scoring API

Проект предсказания кредитного скоринга на основе датасета German Credit (OpenML). 
Включает в себя EDA, feature engineering, подбор гиперпараметров и развертывание модели в виде REST API сервиса.

## Структура проекта

- `research/credit_scoring.ipynb` — Jupyter Notebook с EDA, обучением пайплайна и подбором кастомного порога (threshold).
- `main.py` — FastAPI приложение для инференса модели.
- `Dockerfile` — Инструкция для упаковки сервиса в Docker.
- `credit_model.pkl` — Сериализованная sklearn Pipeline модель с кастомным порогом.

## Исследование (Colab)

Блокнот с полным циклом исследования доступен в папке `research/`. 

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/MIS21/german_credit_api/blob/main/research/german_credit.ipynb)

## Развёртывание(Docker)

Сервис можно запустить за одну минуту. Просто скопируйте и вставьте следующий блок команд в терминал:

```bash
# 1. Клонируем репозиторий
git clone https://github.com/MIS21/german_credit_api.git

# 2. Переходим в папку проекта
cd german_credit_api

# 3. Собираем Docker-образ
docker build -t credit-api .

# 4. Запускаем контейнер
docker run -d -p 8000:8000 --name credit-api credit-api
```

### Проверка работоспособности

После запуска сервиса, вы можете проверить его работу, отправив тестовый запрос:

**Linux / macOS:**
```bash
curl -X 'POST' \
  'http://localhost:8000/predict' \
  -H 'accept: application/json' \
  -H 'Content-Type: application/json' \
  -d '{
  "checking_status": "<0", "duration": 12, "credit_history": "critical/other existing credit",
  "purpose": "radio/tv", "credit_amount": 1500, "savings_status": "<100",
  "employment": "1<=X<4", "installment_commitment": 2, "personal_status": "male single",
  "other_parties": "none", "residence_since": 2, "property_magnitude": "real estate",
  "age": 35, "other_payment_plans": "none", "housing": "own", "existing_credits": 1,
  "job": "skilled", "num_dependents": 1, "own_telephone": "yes", "foreign_worker": "yes"
}'
```

**Windows (PowerShell):**
```powershell
Invoke-RestMethod -Uri "http://localhost:8000/predict" -Method Post -ContentType "application/json" -Body '{
  "checking_status": "<0", "duration": 12, "credit_history": "critical/other existing credit",
  "purpose": "radio/tv", "credit_amount": 1500, "savings_status": "<100",
  "employment": "1<=X<4", "installment_commitment": 2, "personal_status": "male single",
  "other_parties": "none", "residence_since": 2, "property_magnitude": "real estate",
  "age": 35, "other_payment_plans": "none", "housing": "own", "existing_credits": 1,
  "job": "skilled", "num_dependents": 1, "own_telephone": "yes", "foreign_worker": "yes"
}'
```

Если всё прошло успешно, API вернет предсказание:
```json
{
  "prediction": 0,
  "prediction_label": "Good",
  "probabilities": {
    "Good (0)": 0.85,
    "Bad (1)": 0.15
  }
}
```


