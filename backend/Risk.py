"""Ferramenta 3: Índice de Risco Cíclico, coordenada tática e trava de governança."""
import math

from backend.config import DISTANCIA_TATICA_KM, MESES
from backend.data import carregar_dataset


def _clamp(x, lo, hi):
    return max(lo, min(hi, x))


def calcular_ordem(lat, lon, recorrencia_anos, umidade_pct, velocidade_vento_kmh, direcao_vento_graus,
           corredor_id, status_projeto_carbono, mes_ref) -> dict:
    df = carregar_dataset()
    linha = df[df["corredor_id"] == corredor_id]
    mes_pico = int(linha.iloc[0]["mes_pico_num"]) if not linha.empty else 9
    carbono = int(linha.iloc[0]["carbono_ameacado_ton"]) if not linha.empty else 0

    # Índice de Risco Cíclico (0–100): recorrência 40 + umidade 25 + vento 20 + sazonalidade 15
    pts_rec = _clamp(recorrencia_anos / 5, 0, 1) * 40
    pts_umid = _clamp((60 - umidade_pct) / 45, 0, 1) * 25
    pts_vento = _clamp(velocidade_vento_kmh / 40, 0, 1) * 20
    dm = abs(mes_ref - mes_pico)
    dm = min(dm, 12 - dm)
    pts_saz = max(0.0, 1 - dm / 3) * 15
    indice = round(pts_rec + pts_umid + pts_vento + pts_saz, 1)
    nivel = "CRÍTICO" if indice >= 60 else "ALTO" if indice >= 45 else "MODERADO" if indice >= 30 else "BAIXO"

    # Coordenada tática a ~4 km na linha de propagação (vento "vem de" direcao → fogo vai para direcao+180)
    rumo = (direcao_vento_graus + 180) % 360
    rad = math.radians(rumo)
    lat_t = lat + (DISTANCIA_TATICA_KM * math.cos(rad)) / 111.32
    lon_t = lon + (DISTANCIA_TATICA_KM * math.sin(rad)) / (111.32 * math.cos(math.radians(lat)))

    # Trava de governança verde
    s = status_projeto_carbono.lower()
    sem_aceiros = ("sem aceiros" in s) or ("sem plano" in s)
    buffer_ok = "buffer" in s
    if recorrencia_anos >= 4 and sem_aceiros and not buffer_ok:
        decisao = "BLOQUEIO PREVENTIVO"
        acao = ("Emissão/transação de créditos de carbono e liberação de financiamento verde BLOQUEADAS até "
                "comprovação de aceiros e plano de contenção. Acionar buffer de salvaguarda (20%).")
        bloqueado, buffer_t = carbono, int(carbono * 0.20)
    elif recorrencia_anos >= 4 and buffer_ok:
        decisao = "LIBERAÇÃO CONDICIONADA"
        acao = "Buffer de salvaguarda já acionado: manter monitoramento reforçado e auditoria dos aceiros em 15 dias."
        bloqueado, buffer_t = 0, int(carbono * 0.20)
    elif sem_aceiros:
        decisao = "ALERTA — EXIGIR PLANO DE CONTENÇÃO"
        acao = "Notificar o proprietário: apresentar plano de contenção antes do próximo ciclo de seca."
        bloqueado, buffer_t = 0, 0
    else:
        decisao = "MONITORAMENTO"
        acao = "Aceiros comprovados e recorrência controlada: manter vigilância e revalidar após o pico sazonal."
        bloqueado, buffer_t = 0, 0

    return {
        "indice_risco_ciclico": indice, "nivel_risco": nivel,
        "componentes": {"recorrencia": round(pts_rec, 1), "umidade": round(pts_umid, 1),
                        "vento": round(pts_vento, 1), "sazonalidade": round(pts_saz, 1)},
        "mes_referencia": MESES[mes_ref - 1], "mes_pico_historico": MESES[mes_pico - 1],
        "direcao_propagacao_graus": round(rumo, 1),
        "coordenada_tatica": {"lat": round(lat_t, 5), "lon": round(lon_t, 5),
                              "distancia_km": DISTANCIA_TATICA_KM},
        "posicionamento": "Brigada preventiva + abertura de aceiro perpendicular ao vetor do vento, "
                          f"a {DISTANCIA_TATICA_KM:.0f} km do ponto de risco, na linha de propagação.",
        "governanca": {"decisao": decisao, "acao": acao, "creditos_bloqueados_tco2e": bloqueado,
                       "buffer_salvaguarda_tco2e": buffer_t, "corredor_id": corredor_id},
    }
