"""Constantes do backend."""
from pathlib import Path

MODEL_ID = "gemini-2.5-flash"
CSV_PATH = Path(__file__).resolve().parent.parent / "historico_ciclico_queimadas.csv"
OPEN_METEO_URL = "https://api.open-meteo.com/v1/forecast"
DISTANCIA_TATICA_KM = 4.0
MESES = ["Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho", "Julho",
         "Agosto", "Setembro", "Outubro", "Novembro", "Dezembro"]
