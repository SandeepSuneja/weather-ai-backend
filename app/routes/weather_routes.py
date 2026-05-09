from fastapi import APIRouter

from app.services.weather_service import get_weather
from app.services.ai_service import generate_weather_response

router = APIRouter()

@router.get("/weather/ask")
def ask_weather(city: str, question: str):

    weather_data = get_weather(city)

    ai_response = generate_weather_response(
        weather_data,
        question
    )

    return {
        "weather": weather_data,
        "answer": ai_response
    }