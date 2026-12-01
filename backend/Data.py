"""Acesso ao dataset histórico e ferramenta 1 (padrão cíclico)."""
import math
from functools import lru_cache

import pandas as pd

from backend.config import CSV_PATH


@lru_cache(maxsize=1)
def carregar_dataset() -> pd.DataFrame:
    return pd.read_csv(CSV_PATH)


def haversine_km(lat1, lon1, lat2, lon2) -> float:
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dphi, dl = p2 - p1, math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def consultar_corredor(lat: float, lon: float) -> dict:
    df = carregar_dataset()
    d = df.apply(lambda r: haversine_km(lat, lon, r["lat"], r["lon"]), axis=1)
    r = df.loc[d.idxmin()]
    return {
        "corredor_id": r["corredor_id"], "regiao": r["regiao"], "uf": r["uf"], "bioma": r["bioma"],
        "distancia_ao_corredor_km": round(float(d.min()), 1),
        "anos_recorrencia_ultimos_5": int(r["anos_recorrencia_ultimos_5"]),
        "recorrencia_texto": f"{int(r['anos_recorrencia_ultimos_5'])} de 5 anos",
        "mes_pico_historico": r["mes_pico_historico"], "mes_pico_num": int(r["mes_pico_num"]),
        "media_hectares_queimados_ano": int(r["media_hectares_queimados_ano"]),
        "carbono_ameacado_ton": int(r["carbono_ameacado_ton"]),
        "propriedade_monitorada": r["propriedade_monitorada"],
        "status_projeto_carbono": r["status_projeto_carbono"],
        "lat_corredor": float(r["lat"]), "lon_corredor": float(r["lon"]),
    }
