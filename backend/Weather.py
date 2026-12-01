"""Ferramenta 2: telemetria ao vivo (Open-Meteo, sem chave) com fallback seguro."""
import datetime as dt

import requests

from backend.config import OPEN_METEO_URL


def buscar_clima(lat: float, lon: float) -> dict:
    params = {
        "latitude": lat, "longitude": lon, "timezone": "auto", "wind_speed_unit": "kmh",
        "current": "temperature_2m,relative_humidity_2m,wind_speed_10m,wind_direction_10m",
        "daily": "precipitation_sum", "past_days": 7, "forecast_days": 1,
    }
    try:
        resp = requests.get(OPEN_METEO_URL, params=params, timeout=8)
        resp.raise_for_status()
        j = resp.json()
        cur = j["current"]
        chuva = [x for x in j.get("daily", {}).get("precipitation_sum", []) if x is not None]
        chuva_7d = round(sum(chuva), 1)
        umid = float(cur["relative_humidity_2m"])
        risco_seca = "ALTO" if (chuva_7d < 5 and umid < 40) else "MODERADO" if (chuva_7d < 15 and umid < 60) else "BAIXO"
        return {
            "fonte": "Open-Meteo (ao vivo)", "temperatura_c": float(cur["temperature_2m"]),
            "umidade_pct": umid, "velocidade_vento_kmh": float(cur["wind_speed_10m"]),
            "direcao_vento_graus": float(cur["wind_direction_10m"]),
            "chuva_acumulada_7d_mm": chuva_7d, "risco_seca": risco_seca, "horario": cur.get("time"),
        }
    except Exception as e:  # fallback seguro (timeout, rede, JSON inesperado)
        return {
            "fonte": f"FALLBACK climatológico (Open-Meteo indisponível: {type(e).__name__})",
            "temperatura_c": 34.0, "umidade_pct": 28.0, "velocidade_vento_kmh": 16.0,
            "direcao_vento_graus": 90.0, "chuva_acumulada_7d_mm": 0.0, "risco_seca": "ALTO",
            "horario": dt.datetime.now().isoformat(timespec="minutes"),
        }
