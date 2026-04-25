import pandas as pd
import pickle
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from sklearn.base import BaseEstimator, TransformerMixin
from typing import List, Dict, Any
import sys

class FeatureEngineer(BaseEstimator, TransformerMixin):
    def fit(self, X, y=None):
        return self

    def transform(self, X):
        X_new = X.copy()
        credit = X_new['credit_amount'].astype(float)
        duration = X_new['duration'].astype(float)
        age = X_new['age'].astype(float)

        X_new['monthly_payment'] = credit / duration
        X_new['age_at_end_years'] = age + (duration / 12)
        X_new['credit_per_age'] = credit / age
        return X_new


class ModelWithThreshold:
    def __init__(self, model, threshold):
        self.model = model
        self.threshold = threshold

    def predict(self, X):
        probas = self.model.predict_proba(X)[:, 1]
        return (probas >= self.threshold).astype(int)

    def predict_proba(self, X):
        return self.model.predict_proba(X)


sys.modules['__main__'].FeatureEngineer = FeatureEngineer
sys.modules['__main__'].ModelWithThreshold = ModelWithThreshold

class CreditApplication(BaseModel):
    checking_status: str
    duration: float
    credit_history: str
    purpose: str
    credit_amount: float
    savings_status: str
    employment: str
    installment_commitment: float
    personal_status: str
    other_parties: str
    residence_since: float
    property_magnitude: str
    age: float
    other_payment_plans: str
    housing: str
    existing_credits: float
    job: str
    num_dependents: float
    own_telephone: str
    foreign_worker: str

    class Config:
        # Пример данных для Swagger UI
        json_schema_extra = {
            "example": {
                "checking_status": "<0",
                "duration": 12,
                "credit_history": "critical/other existing credit",
                "purpose": "radio/tv",
                "credit_amount": 1500,
                "savings_status": "<100",
                "employment": "1<=X<4",
                "installment_commitment": 2,
                "personal_status": "male single",
                "other_parties": "none",
                "residence_since": 2,
                "property_magnitude": "real estate",
                "age": 35,
                "other_payment_plans": "none",
                "housing": "own",
                "existing_credits": 1,
                "job": "skilled",
                "num_dependents": 1,
                "own_telephone": "yes",
                "foreign_worker": "yes"
            }
        }


# 3. Инициализация FastAPI
app = FastAPI(
    title="Credit Scoring API",
    description="Сервис для предсказания кредитного скоринга",
    version="1.0.0"
)

# Глобальная переменная для модели
model: ModelWithThreshold = None


# 4. Загрузка модели при старте приложения
@app.on_event("startup")
def load_model():
    global model
    try:
        with open("credit_model.pkl", "rb") as f:
            model = pickle.load(f)
        print("Модель успешно загружена!")
    except Exception as e:
        print(f"Ошибка при загрузке модели: {e}")
        raise e


# 5. Эндпоинты
@app.get("/")
def root():
    return {"message": "Credit Scoring API is running!"}


@app.post("/predict")
def predict(data: CreditApplication):
    """
    Принимает данные одной заявки и возвращает класс (0 - Good, 1 - Bad)
    с учетом подобранного порога.
    """
    if model is None:
        raise HTTPException(status_code=503, detail="Модель не загружена")

    # Переводим Pydantic модель в DataFrame (требование sklearn Pipeline)
    df = pd.DataFrame([data.dict()])

    try:
        prediction = model.predict(df)[0]
        probas = model.predict_proba(df)[0]

        return {
            "prediction": int(prediction),
            "prediction_label": "Bad" if prediction == 1 else "Good",
            "probabilities": {
                "Good (0)": float(probas[0]),
                "Bad (1)": float(probas[1])
            }
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Ошибка при предсказании: {str(e)}")


@app.post("/predict_batch")
def predict_batch(data: List[CreditApplication]):
    """
    Принимает список заявок и возвращает предсказания для каждой.
    """
    if model is None:
        raise HTTPException(status_code=503, detail="Модель не загружена")

    df = pd.DataFrame([item.dict() for item in data])

    try:
        predictions = model.predict(df)
        probas = model.predict_proba(df)

        results = []
        for pred, prob in zip(predictions, probas):
            results.append({
                "prediction": int(pred),
                "prediction_label": "Bad" if pred == 1 else "Good",
                "probabilities": {
                    "Good (0)": float(prob[0]),
                    "Bad (1)": float(prob[1])
                }
            })
        return {"results": results}
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Ошибка при предсказании: {str(e)}")