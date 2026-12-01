"""Agente autônomo: function calling nativo (google-genai) + 3 ferramentas reais."""
import datetime as dt
import json

from google import genai
from google.genai import types

from backend.config import MODEL_ID
from backend.data import consultar_corredor
from backend.risk import calcular_ordem
from backend.weather import buscar_clima


def criar_ferramentas(ctx: dict, status):
    """Cria as 3 funções expostas ao Gemini (function calling). Cada chamada é logada no st.status."""

    def consultar_padrao_ciclico(lat: float, lon: float) -> str:
        """Lê o histórico cíclico de queimadas (5 anos) e retorna o corredor histórico mais próximo da coordenada,
        com recorrência, mês de pico, hectares queimados, carbono ameaçado, propriedade monitorada e status do projeto de carbono.

        Args:
            lat: Latitude em graus decimais.
            lon: Longitude em graus decimais.
        """
        status.write(f"🛠️ **Gemini → `consultar_padrao_ciclico`**(lat=`{lat:.4f}`, lon=`{lon:.4f}`)")
        res = consultar_corredor(lat, lon)
        ctx["consulta"] = res
        status.write(f"↳ `{res['corredor_id']}` • {res['regiao']} • recorrência **{res['recorrencia_texto']}** "
                     f"• pico: {res['mes_pico_historico']} • carbono: {res['carbono_ameacado_ton']:,} t".replace(",", "."))
        return json.dumps(res, ensure_ascii=False)

    def obter_clima_e_risco_seca(lat: float, lon: float) -> str:
        """Obtém telemetria meteorológica ao vivo (Open-Meteo): temperatura, umidade relativa, velocidade e direção
        do vento (graus de onde o vento VEM), chuva dos últimos 7 dias e risco de seca naquela coordenada.

        Args:
            lat: Latitude em graus decimais.
            lon: Longitude em graus decimais.
        """
        status.write(f"🛠️ **Gemini → `obter_clima_e_risco_seca`**(lat=`{lat:.4f}`, lon=`{lon:.4f}`)")
        res = buscar_clima(lat, lon)
        ctx["clima"] = res
        status.write(f"↳ {res['fonte']} • {res['temperatura_c']:.1f}°C • UR **{res['umidade_pct']:.0f}%** • "
                     f"vento **{res['velocidade_vento_kmh']:.1f} km/h** de `{res['direcao_vento_graus']:.0f}°` • "
                     f"seca: {res['risco_seca']}")
        return json.dumps(res, ensure_ascii=False)

    def ordenar_prevencao_e_governanca(lat: float, lon: float, recorrencia_anos: int, umidade_pct: float,
                                       velocidade_vento_kmh: float, direcao_vento_graus: float,
                                       corredor_id: str, status_projeto_carbono: str) -> str:
        """Calcula o Índice de Risco Cíclico (0–100), as coordenadas táticas (~4 km na linha de propagação do vento)
        para posicionar brigadas e abrir aceiros antes da ignição, e executa a trava de governança verde
        (bloqueio preventivo de créditos de carbono em áreas reincidentes sem aceiros comprovados).

        Args:
            lat: Latitude do ponto de risco.
            lon: Longitude do ponto de risco.
            recorrencia_anos: Anos com fogo nos últimos 5 (0 a 5).
            umidade_pct: Umidade relativa do ar em %.
            velocidade_vento_kmh: Velocidade do vento em km/h.
            direcao_vento_graus: Direção de onde o vento vem, em graus (0 a 360).
            corredor_id: Identificador do corredor retornado por consultar_padrao_ciclico.
            status_projeto_carbono: Status do projeto de carbono retornado por consultar_padrao_ciclico.
        """
        status.write(f"🛠️ **Gemini → `ordenar_prevencao_e_governanca`**(corredor=`{corredor_id}`, "
                     f"rec=`{recorrencia_anos}`, UR=`{umidade_pct:.0f}%`, vento=`{velocidade_vento_kmh:.1f}` km/h)")
        res = calcular_ordem(lat, lon, recorrencia_anos, umidade_pct, velocidade_vento_kmh, direcao_vento_graus,
                     corredor_id, status_projeto_carbono, ctx["mes_ref"])
        ctx["ordem"] = res
        t = res["coordenada_tatica"]
        status.write(f"↳ Índice **{res['indice_risco_ciclico']}** ({res['nivel_risco']}) • ponto tático "
                     f"`{t['lat']}, {t['lon']}` • governança: **{res['governanca']['decisao']}**")
        return json.dumps(res, ensure_ascii=False)

    return [consultar_padrao_ciclico, obter_clima_e_risco_seca, ordenar_prevencao_e_governanca]


SYSTEM_PROMPT = """Você é o Flamboyant Sentinel, agente autônomo de prevenção de queimadas cíclicas e governança verde da Equipe Flamboyant.
PROTOCOLO OBRIGATÓRIO (nesta ordem, sem pular etapas):
1) Chame consultar_padrao_ciclico com a coordenada recebida.
2) Chame obter_clima_e_risco_seca com a mesma coordenada.
3) Chame ordenar_prevencao_e_governanca usando EXATAMENTE os valores devolvidos nas etapas 1 e 2
   (recorrencia_anos, umidade_pct, velocidade_vento_kmh, direcao_vento_graus, corredor_id, status_projeto_carbono).
4) Só então escreva o parecer final em português do Brasil, em Markdown, com estas seções (## ):
   Diagnóstico Cíclico • Janela Crítica de Ignição • Ordem Operacional de Prevenção (brigadas e aceiros, com as coordenadas táticas em `lat, lon`) •
   Trava de Governança Verde • Justificativa dos Dados.
Regras: nunca invente números; use apenas o que as ferramentas retornaram; tom técnico, objetivo e acionável; máximo de 350 palavras.
Os dados do histórico são sintéticos (demonstração de hackathon) — mencione isso em uma linha na Justificativa."""


def parecer_deterministico(ctx: dict) -> str:
    c, w, o = ctx["consulta"], ctx["clima"], ctx["ordem"]
    t, g = o["coordenada_tatica"], o["governanca"]
    return f"""## Diagnóstico Cíclico
O corredor **{c['regiao']} ({c['uf']}, {c['bioma']})** queimou em **{c['recorrencia_texto']}**, com pico histórico em **{c['mes_pico_historico']}** e média de **{c['media_hectares_queimados_ano']} ha/ano**. Índice de Risco Cíclico: **{o['indice_risco_ciclico']}/100 ({o['nivel_risco']})**.

## Janela Crítica de Ignição
Mês de referência: {o['mes_referencia']} (pico histórico: {o['mes_pico_historico']}). Umidade de {w['umidade_pct']:.0f}%, vento de {w['velocidade_vento_kmh']:.1f} km/h vindo de {w['direcao_vento_graus']:.0f}° e risco de seca {w['risco_seca']}.

## Ordem Operacional de Prevenção
Posicionar brigada preventiva em `{t['lat']}, {t['lon']}` ({t['distancia_km']:.0f} km na direção {o['direcao_propagacao_graus']:.0f}°, linha de propagação) e abrir aceiro perpendicular ao vetor do vento antes da ignição.

## Trava de Governança Verde
**{g['decisao']}** — {g['acao']} Propriedade: {c['propriedade_monitorada']}.

## Justificativa dos Dados
Fonte climática: {w['fonte']}. Histórico sintético para demonstração. *(Parecer em modo de contingência determinístico, sem LLM.)*"""


def montar_ordem_md(ctx: dict, texto: str) -> str:
    c, w, o = ctx["consulta"], ctx["clima"], ctx["ordem"]
    t, g = o["coordenada_tatica"], o["governanca"]
    agora = dt.datetime.now().strftime("%d/%m/%Y %H:%M")
    return f"""# 🔥 Ordem de Prevenção e Governança — CicloFogo
**Flamboyant Sentinel • Equipe Flamboyant • Hack Brasil 2026**
Emitida em: {agora} • Motor: {ctx['modo']}

| Campo | Valor |
|---|---|
| Corredor | `{c['corredor_id']}` — {c['regiao']} ({c['uf']}) |
| Bioma | {c['bioma']} |
| Propriedade monitorada | {c['propriedade_monitorada']} |
| Recorrência (5 anos) | {c['recorrencia_texto']} |
| Índice de Risco Cíclico | **{o['indice_risco_ciclico']} / 100 ({o['nivel_risco']})** |
| Carbono ameaçado | {c['carbono_ameacado_ton']} tCO₂e |
| Vento ao vivo | {w['velocidade_vento_kmh']:.1f} km/h de {w['direcao_vento_graus']:.0f}° |
| Umidade / Temperatura | {w['umidade_pct']:.0f}% / {w['temperatura_c']:.1f}°C |
| Ponto de risco histórico | `{c['lat_corredor']}, {c['lon_corredor']}` |
| **Ponto tático (brigada + aceiro)** | `{t['lat']}, {t['lon']}` ({t['distancia_km']:.0f} km, rumo {o['direcao_propagacao_graus']:.0f}°) |
| **Decisão de governança** | **{g['decisao']}** |
| Créditos bloqueados | {g['creditos_bloqueados_tco2e']} tCO₂e |
| Buffer de salvaguarda | {g['buffer_salvaguarda_tco2e']} tCO₂e |

---

{texto}

---
*Dados históricos sintéticos para demonstração. Clima: {w['fonte']}.*
"""


def executar_agente(row, api_key, mes_ref: int, status) -> dict:
    """Executa a missão. `status` é qualquer objeto com .write(str) (ex.: st.status)."""
    lat, lon = float(row["lat"]), float(row["lon"])
    ctx = {"consulta": None, "clima": None, "ordem": None, "mes_ref": mes_ref,
           "modo": f"Gemini ({MODEL_ID})", "texto": None, "origem": (lat, lon)}
    tools = criar_ferramentas(ctx, status)
    texto = None
    if api_key:
        try:
            client = genai.Client(api_key=api_key)
            status.write(f"🧠 Enviando missão ao **{MODEL_ID}** com 3 ferramentas (function calling nativo)…")
            resp = client.models.generate_content(
                model=MODEL_ID,
                contents=f"Avalie o risco cíclico de fogo e emita a ordem operacional para a coordenada "
                         f"lat={lat}, lon={lon}.",
                config=types.GenerateContentConfig(system_instruction=SYSTEM_PROMPT, tools=tools,
                                                   temperature=0.2),
            )
            texto = resp.text
        except Exception as e:
            status.write(f"⚠️ Gemini indisponível ({type(e).__name__}). Ativando modo de contingência.")
            ctx["modo"] = "Contingência determinística (Gemini indisponível)"
    else:
        status.write("⚠️ Sem GEMINI_API_KEY: executando as ferramentas em modo de contingência determinístico.")
        ctx["modo"] = "Contingência determinística (sem chave)"

    # Garante a sequência completa mesmo se o modelo pular uma etapa ou o LLM falhar
    if ctx["consulta"] is None:
        tools[0](lat, lon)
    if ctx["clima"] is None:
        tools[1](lat, lon)
    if ctx["ordem"] is None:
        c, w = ctx["consulta"], ctx["clima"]
        tools[2](lat, lon, c["anos_recorrencia_ultimos_5"], w["umidade_pct"], w["velocidade_vento_kmh"],
                 w["direcao_vento_graus"], c["corredor_id"], c["status_projeto_carbono"])
    ctx["texto"] = texto or parecer_deterministico(ctx)
    ctx["md"] = montar_ordem_md(ctx, ctx["texto"])
    return ctx
