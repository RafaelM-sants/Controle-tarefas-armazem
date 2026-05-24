import streamlit as st

st.set_page_config(
    page_title="Controle de Movimentação",
    page_icon="🏭",
    layout="wide",
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Share+Tech+Mono&family=Barlow:wght@400;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'Barlow', sans-serif;
    background-color: #0f1117;
    color: #e0e0e0;
}
h1, h2, h3 { font-family: 'Share Tech Mono', monospace; letter-spacing: 2px; }

.stButton > button {
    background: #1a1f2e; color: #f0c040;
    border: 1px solid #f0c040; border-radius: 2px;
    font-family: 'Share Tech Mono', monospace;
    letter-spacing: 1px; padding: 0.5rem 1.4rem;
    transition: all 0.15s ease;
}
.stButton > button:hover { background: #f0c040; color: #0f1117; }

.stTextInput > div > div > input,
.stSelectbox > div > div {
    background-color: #1a1f2e !important;
    color: #e0e0e0 !important;
    border: 1px solid #2e3550 !important;
    border-radius: 2px !important;
    font-family: 'Share Tech Mono', monospace !important;
}

.card {
    background: #1a1f2e;
    border-left: 3px solid #f0c040;
    padding: 12px 16px; margin: 6px 0;
    border-radius: 0;
    font-family: 'Share Tech Mono', monospace;
    font-size: 0.85rem;
}
.card.done      { border-left-color: #3ecf6e; opacity: 0.65; }
.card.pul       { border-left-color: #4da8da; }
.card.pul.done  { border-left-color: #3ecf6e; }
.card.vazia     { border-left-color: #a855f7; }
.card.ocupada   { border-left-color: #3ecf6e; opacity: 0.55; }
.card.aviso     { background: #1a1f2e; }

.tag-done  { color: #3ecf6e; font-weight: 700; }
.tag-pend  { color: #f0c040; font-weight: 700; }
.tag-vazia { color: #a855f7; font-weight: 700; }

.section-title {
    font-family: 'Share Tech Mono', monospace;
    color: #f0c040; font-size: 0.75rem;
    letter-spacing: 3px; text-transform: uppercase;
    border-bottom: 1px solid #2e3550;
    padding-bottom: 6px; margin-bottom: 14px;
}
.section-title.pul   { color: #4da8da; border-bottom-color: #4da8da33; }
.section-title.vazia { color: #a855f7; border-bottom-color: #a855f733; }
</style>
""", unsafe_allow_html=True)

# ── Estado da sessão ─────────────────────────────────────────────────────────
defaults = {
    "lista_recebimento": [],
    "lista_pulmao":      [],
    "lista_ruas_vazias": [],
    "etapa_rec":         "entrada",
    "rascunho_rec":      {},
    "etapa_pul":         "entrada",
    "rascunho_pul":      {},
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

# ── Helpers ──────────────────────────────────────────────────────────────────
def render_lista(lista, css_extra=""):
    if not lista:
        st.info("Nenhuma demanda registrada.")
        return
    pendentes  = [m for m in lista if not m["feito"]]
    concluidas = [m for m in lista if m["feito"]]
    if pendentes:
        st.markdown("**⏳ Pendentes**")
        for i, m in enumerate(pendentes, 1):
            st.markdown(
                f'<div class="card {css_extra}"><span class="tag-pend">[ ] {i}.</span> {m["movimentação"]}</div>',
                unsafe_allow_html=True,
            )
    if concluidas:
        st.markdown("**✅ Concluídas**")
        for m in concluidas:
            st.markdown(
                f'<div class="card {css_extra} done"><span class="tag-done">[✓]</span> {m["movimentação"]}</div>',
                unsafe_allow_html=True,
            )

# ── Header ───────────────────────────────────────────────────────────────────
st.markdown("# 🏭 CONTROLE DE MOVIMENTAÇÃO")
st.markdown(
    '<p style="color:#555;font-family:\'Share Tech Mono\',monospace;'
    'font-size:0.8rem;letter-spacing:2px;">SISTEMA DE ARMAZÉM — RECEBIMENTO & PULMÃO</p>',
    unsafe_allow_html=True,
)
st.divider()

aba_mov, aba_lista, aba_concluir, aba_vazias = st.tabs([
    "📦  MOVIMENTAR", "📋  LISTAR", "✅  CONCLUIR", "🟣  RUAS VAZIAS"
])


# ══════════════════════════════════════════════════════════════════════════════
#  ABA: MOVIMENTAR
# ══════════════════════════════════════════════════════════════════════════════
with aba_mov:
    st.markdown('<p class="section-title">Área de movimentação</p>', unsafe_allow_html=True)
    area = st.selectbox("Qual área?", ["Recebimento", "Pulmão"], key="area_sel")
    st.divider()

    # ── RECEBIMENTO ──────────────────────────────────────────────────────────
    if area == "Recebimento":
        etapa = st.session_state.etapa_rec

        if etapa == "entrada":
            st.markdown('<p class="section-title">Etapa 1 — Dados do recebimento</p>', unsafe_allow_html=True)
            col1, col2 = st.columns(2)
            with col1:
                rec_sku      = st.text_input("SKU recebido",       key="r_sku")
                qtd_plts_rec = st.text_input("Qtd de paletes",     key="r_qtd")
            with col2:
                data_rec     = st.text_input("Data de produção",   key="r_data")
                qual_rua_rec = st.text_input("Rua do recebimento", key="r_rua")

            if st.button("Avançar → Verificação", key="btn_avancar_rec"):
                if all([rec_sku, qtd_plts_rec, data_rec, qual_rua_rec]):
                    recebimento = (
                        f"SKU: {rec_sku.strip().upper()} - "
                        f"{qtd_plts_rec.strip()} PALETES - "
                        f"DATA: {data_rec.strip()} - "
                        f"NA RUA {qual_rua_rec.strip().upper()}"
                    )
                    st.session_state.rascunho_rec = {"recebimento": recebimento}
                    st.session_state.etapa_rec = "verificacao"
                    st.rerun()
                else:
                    st.warning("Preencha todos os campos antes de avançar.")

        elif etapa == "verificacao":
            st.markdown('<p class="section-title">Etapa 2 — Verificação de ruas</p>', unsafe_allow_html=True)
            rec = st.session_state.rascunho_rec.get("recebimento", "")
            st.markdown(f'<div class="card">📦 {rec}</div>', unsafe_allow_html=True)
            rua_verifc = st.text_input("Para quais ruas podemos mandar (verificação)?", key="r_rua_verifc")

            col_a, col_b = st.columns(2)
            with col_a:
                if st.button("← Voltar", key="btn_voltar_verif"):
                    st.session_state.etapa_rec = "entrada"
                    st.rerun()
            with col_b:
                if st.button("Registrar verificação →", key="btn_reg_verif"):
                    if rua_verifc:
                        moviment_verific = f"{rec} | verificar ruas: {rua_verifc.strip().upper()}"
                        st.session_state.lista_recebimento.append({"movimentação": moviment_verific, "feito": False})
                        st.session_state.rascunho_rec["rua_verifc"] = rua_verifc
                        st.session_state.etapa_rec = "confirmacao"
                        st.rerun()
                    else:
                        st.warning("Informe as ruas para verificação.")

        elif etapa == "confirmacao":
            st.markdown('<p class="section-title">Etapa 3 — Confirmação de destino</p>', unsafe_allow_html=True)
            rec = st.session_state.rascunho_rec.get("recebimento", "")
            st.markdown(f'<div class="card">📦 {rec}</div>', unsafe_allow_html=True)
            st.markdown("**Demandas em aberto:**")
            for m in st.session_state.lista_recebimento:
                cls  = "done" if m["feito"] else ""
                icon = "✓" if m["feito"] else " "
                st.markdown(f'<div class="card {cls}">[{icon}] {m["movimentação"]}</div>', unsafe_allow_html=True)

            rua_real = st.text_input("Para qual rua podemos REALMENTE mandar?", key="r_rua_real")
            col_a, col_b = st.columns(2)
            with col_a:
                if st.button("← Voltar", key="btn_voltar_conf"):
                    st.session_state.etapa_rec = "verificacao"
                    st.rerun()
            with col_b:
                if st.button("✅ Confirmar movimentação", key="btn_confirmar_rec"):
                    if rua_real:
                        st.session_state.lista_recebimento.clear()
                        st.session_state.lista_recebimento.append({
                            "movimentação": f"MOVIMENTAR {rec} PARA {rua_real.strip().upper()}",
                            "feito": False,
                        })
                        st.session_state.etapa_rec = "entrada"
                        st.session_state.rascunho_rec = {}
                        st.success("Movimentação de recebimento registrada!")
                        st.rerun()
                    else:
                        st.warning("Informe a rua de destino real.")

    # ── PULMÃO ───────────────────────────────────────────────────────────────
    else:
        etapa_pul = st.session_state.etapa_pul

        if etapa_pul == "entrada":
            st.markdown('<p class="section-title pul">Etapa 1 — Dados do pulmão</p>', unsafe_allow_html=True)
            col1, col2 = st.columns(2)
            with col1:
                rua_pul = st.text_input("Rua do pulmão a abastecer", key="p_rua")
                sku     = st.text_input("SKU dessa rua",              key="p_sku")
            with col2:
                tipo = st.selectbox("Situação do pulmão:", ["Vazio", "Completar"], key="p_tipo")

            st.divider()

            if tipo == "Vazio":
                st.markdown('<p class="section-title pul">Pulmão vazio — encher</p>', unsafe_allow_html=True)
                col1, col2 = st.columns(2)
                with col1:
                    qtd       = st.text_input("Qtd de paletes para encher",     key="p_qtd")
                with col2:
                    rua_verif = st.text_input("Qual rua verificar para tirar?", key="p_verif")

                if st.button("Avançar → Confirmação", key="btn_avancar_pul_v"):
                    if all([rua_pul, sku, qtd, rua_verif]):
                        st.session_state.rascunho_pul = {
                            "tipo":      "vazio",
                            "rua_pul":   rua_pul.strip().upper(),
                            "sku":       sku.strip().upper(),
                            "qtd":       qtd.strip(),
                            "rua_verif": rua_verif.strip().upper(),
                        }
                        st.session_state.etapa_pul = "confirmacao"
                        st.rerun()
                    else:
                        st.warning("Preencha todos os campos antes de avançar.")

            else:
                st.markdown('<p class="section-title pul">Pulmão incompleto — completar</p>', unsafe_allow_html=True)
                col1, col2 = st.columns(2)
                with col1:
                    qtd_falta       = st.text_input("Quantos paletes faltam para completar?",   key="p_qtd_falta")
                    qual_data_compl = st.text_input("Data dos paletes que já estão na rua?",     key="p_data_compl")
                with col2:
                    rua_verif_c     = st.text_input("Qual rua verificar para tirar essa data?", key="p_verif_c")

                if st.button("Avançar → Confirmação", key="btn_avancar_pul_c"):
                    if all([rua_pul, sku, qtd_falta, qual_data_compl, rua_verif_c]):
                        st.session_state.rascunho_pul = {
                            "tipo":         "completar",
                            "rua_pul":      rua_pul.strip().upper(),
                            "sku":          sku.strip().upper(),
                            "qtd_falta":    qtd_falta.strip(),
                            "data_compl":   qual_data_compl.strip(),
                            "rua_verif_c":  rua_verif_c.strip().upper(),
                        }
                        st.session_state.etapa_pul = "confirmacao"
                        st.rerun()
                    else:
                        st.warning("Preencha todos os campos antes de avançar.")

        elif etapa_pul == "confirmacao":
            r = st.session_state.rascunho_pul

            if r["tipo"] == "vazio":
                st.markdown('<p class="section-title pul">Etapa 2 — Confirmação (Vazio)</p>', unsafe_allow_html=True)
                st.markdown(
                    f'<div class="card pul aviso">🔵 Precisamos de <b>{r["qtd"]}</b> paletes do SKU <b>{r["sku"]}</b> '
                    f'para encher a rua <b>{r["rua_pul"]}</b><br>'
                    f'Vamos tirar da menor data — verificar: <b>{r["rua_verif"]}</b></div>',
                    unsafe_allow_html=True,
                )
                col1, col2 = st.columns(2)
                with col1:
                    rua_real   = st.text_input("De qual rua podemos REALMENTE tirar?", key="p_real_tirar")
                with col2:
                    data_menor = st.text_input("Qual a data dessa rua?",               key="p_data_menor")

                col_a, col_b = st.columns(2)
                with col_a:
                    if st.button("← Voltar", key="btn_voltar_pul_v"):
                        st.session_state.etapa_pul = "entrada"
                        st.rerun()
                with col_b:
                    if st.button("✅ Confirmar movimentação", key="btn_confirmar_pul_v"):
                        if rua_real and data_menor:
                            moviment = (
                                f"TIRAR {r['qtd']} DO SKU {r['sku']} "
                                f"DA RUA {rua_real.strip().upper()} PARA {r['rua_pul']} "
                                f"COM A DATA {data_menor.strip()}"
                            )
                            st.session_state.lista_pulmao.append({"movimentação": moviment, "feito": False})
                            st.session_state.etapa_pul = "entrada"
                            st.session_state.rascunho_pul = {}
                            st.success("Movimentação de pulmão registrada!")
                            st.rerun()
                        else:
                            st.warning("Informe a rua e a data antes de confirmar.")

            else:
                st.markdown('<p class="section-title pul">Etapa 2 — Confirmação (Completar)</p>', unsafe_allow_html=True)
                st.markdown(
                    f'<div class="card pul aviso">🔵 Faltam <b>{r["qtd_falta"]}</b> paletes do SKU <b>{r["sku"]}</b> '
                    f'na rua <b>{r["rua_pul"]}</b> — data já na rua: <b>{r["data_compl"]}</b><br>'
                    f'Verificar rua: <b>{r["rua_verif_c"]}</b></div>',
                    unsafe_allow_html=True,
                )
                col1, col2 = st.columns(2)
                with col1:
                    rua_real_c      = st.text_input("De qual rua podemos REALMENTE tirar?", key="p_real_c")
                with col2:
                    data_rua_tirada = st.text_input("Qual a data dessa rua?",               key="p_data_tirada")

                col_a, col_b = st.columns(2)
                with col_a:
                    if st.button("← Voltar", key="btn_voltar_pul_c"):
                        st.session_state.etapa_pul = "entrada"
                        st.rerun()
                with col_b:
                    if st.button("✅ Confirmar movimentação", key="btn_confirmar_pul_c"):
                        if rua_real_c and data_rua_tirada:
                            moviment = (
                                f"TIRAR {r['qtd_falta']} DO SKU {r['sku']} "
                                f"DA RUA {rua_real_c.strip().upper()} PARA {r['rua_pul']} "
                                f"COM A DATA {data_rua_tirada.strip()}"
                            )
                            st.session_state.lista_pulmao.append({"movimentação": moviment, "feito": False})
                            st.session_state.etapa_pul = "entrada"
                            st.session_state.rascunho_pul = {}
                            st.success("Movimentação de pulmão registrada!")
                            st.rerun()
                        else:
                            st.warning("Informe a rua e a data antes de confirmar.")


# ══════════════════════════════════════════════════════════════════════════════
#  ABA: LISTAR
# ══════════════════════════════════════════════════════════════════════════════
with aba_lista:
    st.markdown('<p class="section-title">Demandas registradas</p>', unsafe_allow_html=True)
    lista_do = st.selectbox("Listar área:", ["Recebimento", "Pulmão"], key="lista_area")

    if lista_do == "Recebimento":
        st.markdown("### 📦 DEMANDAS DO RECEBIMENTO")
        render_lista(st.session_state.lista_recebimento)
    else:
        st.markdown("### 🔵 DEMANDAS DO PULMÃO")
        render_lista(st.session_state.lista_pulmao, css_extra="pul")


# ══════════════════════════════════════════════════════════════════════════════
#  ABA: CONCLUIR
# ══════════════════════════════════════════════════════════════════════════════
with aba_concluir:
    st.markdown('<p class="section-title">Marcar demandas como concluídas</p>', unsafe_allow_html=True)
    conclu_do = st.selectbox("Concluir demanda de:", ["Recebimento", "Pulmão"], key="concluir_area")

    lista_key   = "lista_recebimento" if conclu_do == "Recebimento" else "lista_pulmao"
    lista_ativa = st.session_state[lista_key]
    css_extra   = "" if conclu_do == "Recebimento" else "pul"

    if not lista_ativa:
        st.info("Nenhuma demanda para concluir.")
    else:
        for i, m in enumerate(lista_ativa):
            col_chk, col_txt = st.columns([0.06, 0.94])
            with col_chk:
                novo = st.checkbox("", value=m["feito"], key=f"chk_{lista_key}_{i}")
                if novo != m["feito"]:
                    st.session_state[lista_key][i]["feito"] = novo
                    st.rerun()
            with col_txt:
                cls  = "done" if m["feito"] else ""
                icon = "✓" if m["feito"] else " "
                st.markdown(
                    f'<div class="card {css_extra} {cls}">[{icon}] {m["movimentação"]}</div>',
                    unsafe_allow_html=True,
                )

        st.divider()
        if st.button(f"🗑️ Limpar lista de {conclu_do}", key="btn_limpar"):
            st.session_state[lista_key].clear()
            if lista_key == "lista_recebimento":
                st.session_state.etapa_rec = "entrada"
            else:
                st.session_state.etapa_pul = "entrada"
            st.rerun()


# ══════════════════════════════════════════════════════════════════════════════
#  ABA: RUAS VAZIAS
# ══════════════════════════════════════════════════════════════════════════════
with aba_vazias:
    st.markdown('<p class="section-title vazia">Controle de ruas vazias</p>', unsafe_allow_html=True)

    col_form, col_lista = st.columns([1, 1], gap="large")

    # ── Formulário de registro ────────────────────────────────────────────────
    with col_form:
        st.markdown('<p class="section-title vazia">Registrar rua vazia</p>', unsafe_allow_html=True)
        rua_vazia   = st.text_input("Qual rua está vazia?",      key="rv_rua")
        sku_lado    = st.text_input("SKU da rua ao lado:",        key="rv_sku_lado")

        if st.button("➕ Registrar rua vazia", key="btn_add_vazia"):
            if rua_vazia and sku_lado:
                st.session_state.lista_ruas_vazias.append({
                    "rua":      rua_vazia.strip().upper(),
                    "sku_lado": sku_lado.strip().upper(),
                    "ocupada":  False,
                })
                st.success(f"Rua {rua_vazia.strip().upper()} registrada!")
                st.rerun()
            else:
                st.warning("Preencha a rua e o SKU ao lado.")

    # ── Lista de ruas vazias ──────────────────────────────────────────────────
    with col_lista:
        st.markdown('<p class="section-title vazia">Ruas cadastradas</p>', unsafe_allow_html=True)

        lista_rv = st.session_state.lista_ruas_vazias
        if not lista_rv:
            st.info("Nenhuma rua vazia registrada.")
        else:
            vazias   = [r for r in lista_rv if not r["ocupada"]]
            ocupadas = [r for r in lista_rv if r["ocupada"]]

            if vazias:
                st.markdown("**🟣 Disponíveis**")
                for r in vazias:
                    st.markdown(
                        f'<div class="card vazia">'
                        f'<span class="tag-vazia">VAZIA</span> — Rua <b>{r["rua"]}</b> '
                        f'| SKU ao lado: <b>{r["sku_lado"]}</b></div>',
                        unsafe_allow_html=True,
                    )

            if ocupadas:
                st.markdown("**✅ Já ocupadas**")
                for r in ocupadas:
                    st.markdown(
                        f'<div class="card ocupada">'
                        f'<span class="tag-done">[✓]</span> Rua <b>{r["rua"]}</b> '
                        f'| SKU ao lado: <b>{r["sku_lado"]}</b></div>',
                        unsafe_allow_html=True,
                    )

    # ── Marcar como ocupada ───────────────────────────────────────────────────
    vazias_disponiveis = [r for r in st.session_state.lista_ruas_vazias if not r["ocupada"]]
    if vazias_disponiveis:
        st.divider()
        st.markdown('<p class="section-title vazia">Marcar rua como ocupada</p>', unsafe_allow_html=True)
        opcoes = {f"Rua {r['rua']} (ao lado: {r['sku_lado']})": i
                  for i, r in enumerate(st.session_state.lista_ruas_vazias) if not r["ocupada"]}
        escolha = st.selectbox("Qual rua foi ocupada?", list(opcoes.keys()), key="rv_ocupar_sel")

        if st.button("✅ Marcar como ocupada", key="btn_ocupar"):
            idx = opcoes[escolha]
            st.session_state.lista_ruas_vazias[idx]["ocupada"] = True
            st.success(f"Rua marcada como ocupada!")
            st.rerun()