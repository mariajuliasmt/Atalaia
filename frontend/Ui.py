"""Interface Streamlit (frontend) do CicloFogo."""
import datetime as dt
import os
from textwrap import dedent

import pandas as pd
import streamlit as st

from backend.agent import executar_agente
from backend.config import MESES
from backend.data import carregar_dataset
from frontend.styles import CSS

CENARIOS = {
    "COR-TO-001": "🔥 Vale do Araguaia (TO) — Recorrência 5/5 anos (Crítico)",
    "COR-MS-002": "🌿 Corredor Pantanal Sul (MS) — Recorrência 4/5 anos (Alto Risco)",
    "COR-PB-003": "🌵 Cariri Oriental (PB) — Ciclo Caatinga (Monitoramento)",
}

C_RED, C_AMBER, C_GREEN = "#FF3B1D", "#F59E0B", "#10B981"


def rodar_agente_na_ui(row, api_key, mes_ref, slot) -> dict:
    with slot:
        with st.status("🛰️ Agente Flamboyant Sentinel em operação…", expanded=True) as status:
            ctx = executar_agente(row, api_key, mes_ref, status)
            status.update(label="✅ Ordem de Prevenção e Governança emitida", state="complete", expanded=False)
    return ctx


def obter_api_key() -> str | None:
    k = os.environ.get("GEMINI_API_KEY")
    if k:
        return k
    try:
        k = st.secrets.get("GEMINI_API_KEY")
    except Exception:
        k = None
    return k or st.session_state.get("sidebar_key") or None


def main() -> None:
    st.set_page_config(page_title="CicloFogo • Flamboyant Sentinel", page_icon="🔥",
                       layout="wide", initial_sidebar_state="collapsed")
    st.markdown(CSS, unsafe_allow_html=True)
    with st.sidebar:
        st.markdown("### ⚙️ Painel do Agente")
        st.text_input("GEMINI_API_KEY (opcional)", type="password", key="sidebar_key",
                      help="Usada apenas se não houver GEMINI_API_KEY no ambiente ou em st.secrets. Nunca é gravada.")
        mes_ref = st.selectbox("Mês de referência (sazonalidade)", range(1, 13), index=dt.date.today().month - 1,
                               format_func=lambda m: MESES[m - 1],
                               help="Padrão: mês atual. Selecione agosto/setembro para simular o pico da seca.")
        api_key = obter_api_key()
        st.caption("🔑 Chave detectada — Gemini ativo." if api_key else "🔑 Sem chave — modo contingência.")
        st.caption("Equipe Flamboyant • Hack Brasil 2026")

    # ───────────────────────────── Hero ─────────────────────────────
    st.markdown(dedent("""
    <span class="badge">EQUIPE FLAMBOYANT • HACK BRASIL 2026</span>
    <div class="hero-title">Ciclo<span>Fogo</span></div>
    <div class="hero-sub"><b>Flamboyant Sentinel</b> — agente autônomo que cruza <b>5 anos de recorrência cíclica</b> com
    <b>telemetria meteorológica ao vivo</b> para prever a janela de ignição, posicionar brigadas e aceiros
    <b>contra o vetor do vento</b> e travar créditos de carbono de propriedades reincidentes — antes do fogo sair de controle.</div>
    """), unsafe_allow_html=True)

    # ───────────────────────────── Cenários ─────────────────────────────
    df = carregar_dataset()
    st.markdown('<div class="micro">// Seleção rápida de corredores críticos</div>', unsafe_allow_html=True)
    cols = st.columns(3)
    for col, (cid, rotulo) in zip(cols, CENARIOS.items()):
        if col.button(rotulo, key=f"btn_{cid}"):
            st.session_state["sel"] = cid
            st.session_state.pop("resultado", None)

    sel = st.session_state.get("sel")
    slot = st.container()

    if sel:
        row = df[df["corredor_id"] == sel].iloc[0]
        st.markdown(
            f'<div class="glass" style="margin-top:1rem"><span class="micro" style="margin:0">Cenário ativo</span><br>'
            f'<span style="font-family:\'Bricolage Grotesque\';font-weight:800;font-size:1.5rem;letter-spacing:-0.03em">'
            f'{row["regiao"]} ({row["uf"]})</span> '
            f'<span class="mono" style="color:#6F837B;font-size:.8rem">• {row["bioma"]} • {row["lat"]}, {row["lon"]} • '
            f'{row["propriedade_monitorada"]}</span></div>', unsafe_allow_html=True)
        st.write("")
        if st.button("🚀  ACIONAR AGENTE SENTINEL", type="primary", key="run"):
            st.session_state["resultado"] = rodar_agente_na_ui(row, api_key, mes_ref, slot)
            st.session_state["resultado_id"] = sel
    else:
        st.info("Selecione um dos corredores acima para carregar o cenário e acionar o agente.")

    res = st.session_state.get("resultado") if sel and st.session_state.get("resultado_id") == sel else None

    # ───────────────────────────── KPIs ─────────────────────────────
    st.markdown("<hr>", unsafe_allow_html=True)
    st.markdown('<div class="micro">// Painel de KPIs em tempo real</div>', unsafe_allow_html=True)
    k1, k2, k3, k4 = st.columns(4)
    if res:
        o, c, w = res["ordem"], res["consulta"], res["clima"]
        k1.metric("Índice de Risco Cíclico", f"{o['indice_risco_ciclico']:.0f}/100", o["nivel_risco"],
                  delta_color="inverse" if o["nivel_risco"] in ("CRÍTICO", "ALTO") else "off")
        k2.metric("Recorrência (5 anos)", f"{c['anos_recorrencia_ultimos_5']}/5", f"pico: {c['mes_pico_historico']}",
                  delta_color="off")
        k3.metric("Carbono Ameaçado (tCO₂e)", f"{c['carbono_ameacado_ton']:,}".replace(",", "."),
                  o["governanca"]["decisao"], delta_color="off")
        k4.metric("Vento ao Vivo (km/h)", f"{w['velocidade_vento_kmh']:.1f}", f"de {w['direcao_vento_graus']:.0f}°",
                  delta_color="off")
    elif sel:
        r0 = df[df["corredor_id"] == sel].iloc[0]
        k1.metric("Índice de Risco Cíclico", "—", "aguardando agente", delta_color="off")
        k2.metric("Recorrência (5 anos)", f"{int(r0['anos_recorrencia_ultimos_5'])}/5", f"pico: {r0['mes_pico_historico']}",
                  delta_color="off")
        k3.metric("Carbono Ameaçado (tCO₂e)", f"{int(r0['carbono_ameacado_ton']):,}".replace(",", "."), "dataset",
                  delta_color="off")
        k4.metric("Vento ao Vivo (km/h)", "—", "aguardando agente", delta_color="off")
    else:
        for k, n in zip((k1, k2, k3, k4), ("Índice de Risco Cíclico", "Recorrência (5 anos)",
                                            "Carbono Ameaçado (tCO₂e)", "Vento ao Vivo (km/h)")):
            k.metric(n, "—")

    # ───────────────────────────── Mapa + Relatório ─────────────────────────────
    if sel:
        st.markdown("<hr>", unsafe_allow_html=True)
        cm, cr = st.columns([1, 1.15], gap="large")
        with cm:
            st.markdown('<div class="micro">// Visualização espacial</div>', unsafe_allow_html=True)
            r0 = df[df["corredor_id"] == sel].iloc[0]
            pontos = [{"lat": float(r0["lat"]), "lon": float(r0["lon"]), "color": C_RED, "size": 2200}]
            if res:
                t = res["ordem"]["coordenada_tatica"]
                pontos.append({"lat": t["lat"], "lon": t["lon"], "color": C_GREEN, "size": 2200})
            st.map(pd.DataFrame(pontos), latitude="lat", longitude="lon", color="color", size="size", height=430)
            st.markdown(
                f'<div class="legend"><span class="dot" style="background:{C_RED}"></span>Ponto de risco histórico &nbsp;&nbsp;'
                f'<span class="dot" style="background:{C_GREEN}"></span>Ponto tático de interceptação (brigada + aceiro)</div>',
                unsafe_allow_html=True)
            if res:
                t, o = res["ordem"]["coordenada_tatica"], res["ordem"]
                st.markdown(
                    f'<div class="glass mono" style="margin-top:.8rem;font-size:.85rem">'
                    f'ORIGEM &nbsp;{r0["lat"]}, {r0["lon"]}<br>'
                    f'TÁTICO &nbsp;<span style="color:{C_GREEN}">{t["lat"]}, {t["lon"]}</span><br>'
                    f'ROTA &nbsp;&nbsp;&nbsp;{o["direcao_propagacao_graus"]:.0f}° • {t["distancia_km"]:.0f} km</div>',
                    unsafe_allow_html=True)
        with cr:
            st.markdown('<div class="micro">// Relatório tático</div>', unsafe_allow_html=True)
            if res:
                g = res["ordem"]["governanca"]
                cls = "sb-red" if "BLOQUEIO" in g["decisao"] else "sb-amber" if ("ALERTA" in g["decisao"] or "CONDICIONADA" in g["decisao"]) else "sb-green"
                st.markdown(f'<span class="status-badge {cls}">{g["decisao"]}</span> '
                            f'<span class="mono" style="color:#6F837B;font-size:.75rem">&nbsp;motor: {res["modo"]}</span>',
                            unsafe_allow_html=True)
                st.markdown('<div class="glass report" style="margin-top:.7rem">', unsafe_allow_html=True)
                st.markdown(res["texto"])
                st.markdown("</div>", unsafe_allow_html=True)
                st.write("")
                st.download_button("⬇️  Baixar Ordem de Prevenção e Governança (.md)", data=res["md"],
                                   file_name=f"ordem_prevencao_{res['consulta']['corredor_id']}.md",
                                   mime="text/markdown")
            else:
                st.markdown('<div class="glass" style="color:#A9B9B2">Aguardando execução do agente. O parecer operacional '
                            'e o botão de download aparecem aqui.</div>', unsafe_allow_html=True)

    st.markdown("<hr>", unsafe_allow_html=True)
    st.markdown('<div class="mono" style="color:#6F837B;font-size:.75rem;text-align:center">'
                'CICLOFOGO • FLAMBOYANT SENTINEL • EQUIPE FLAMBOYANT • HACK BRASIL 2026 • DADOS HISTÓRICOS SINTÉTICOS • '
                'CUSTO ZERO (GEMINI FREE TIER + OPEN-METEO)</div>', unsafe_allow_html=True)
