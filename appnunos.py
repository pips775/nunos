import streamlit as st
import pandas as pd
import random
import json
import os

# Impostazioni grafiche Nuno's @ The Express
st.set_page_config(page_title="Turni - Nuno's @ The Express", layout="wide")
COLORE_ROSSO_BRAND = "#E50000"  

st.markdown(f"""
    <style>
    div.stButton > button:first-child {{ background-color: {COLORE_ROSSO_BRAND}; color: white; font-weight: bold; font-size: 16px; }}
    h1, h2, h3, h4 {{ color: {COLORE_ROSSO_BRAND} !important; font-family: 'Arial Black', Gadget, sans-serif; }}
    </style>
    """, unsafe_allow_html=True)

st.title("🔴 Nuno's @ The Express")
st.subheader("Pianificatore Automatico Dinamico per Reparti")
st.divider()

# FILE DI SALVATAGGIO SUL DISCO DEL PC
FILE_DATI = "dati_brigata.json"

if "inizializzato" not in st.session_state:
    if os.path.exists(FILE_DATI):
        with open(FILE_DATI, "r") as f:
            dati_locali = json.load(f)
    else:
        dati_locali = {
            "staff": [
                {"Nome": "Chef Simone", "Categoria": "Cucina", "Ore": 40},
                {"Nome": "Chef Christian", "Categoria": "Cucina", "Ore": 40},
                {"Nome": "Chef Antonio", "Categoria": "Pizzeria", "Ore": 40},
                {"Nome": "Chef Rocio", "Categoria": "Pasta", "Ore": 30},
                {"Nome": "Chef Pilar", "Categoria": "Breakfast", "Ore": 40},
                {"Nome": "Ani", "Categoria": "Limpieza", "Ore": 30},
                {"Nome": "Veronica", "Categoria": "Limpieza", "Ore": 30},
                {"Nome": "Vanesa", "Categoria": "Limpieza", "Ore": 30},
            ],
            "orari_turni": {
                "Early": "10:00 - 18:30",
                "Split": "10:00 - 14:00 / 18:00 - 22:30",
                "Late": "14:00 - 22:30",
                "Pasta": "08:00 - 15:00",
                "Breakfast": "08:00 - 15:00",
                "Limpieza M": "Mattina (6h)",
                "Limpieza P": "Pomeriggio (6h)"
            },
            "vincoli_manuali": {}
        }
    st.session_state.staff = dati_locali["staff"]
    st.session_state.orari_turni = dati_locali["orari_turni"]
    st.session_state.vincoli_manuali = dati_locali["vincoli_manuali"]
    st.session_state.df_turni = None
    st.session_state.inizializzato = True

def salva_dati():
    dati = {
        "staff": st.session_state.staff,
        "orari_turni": st.session_state.orari_turni,
        "vincoli_manuali": st.session_state.vincoli_manuali
    }
    with open(FILE_DATI, "w") as f:
        json.dump(dati, f)

# --- SEZIONE A: CONFIGURAZIONE ORARI ---
st.header("⚙️ A. Configurazione Turni e Orari")
col_t1, col_t2 = st.columns(2)
with col_t1: nome_nuovo_turno = st.text_input("Nome Turno da creare/modificare", placeholder="Es: Early")
with col_t2: orario_nuovo_turno = st.text_input("Orario del Turno", placeholder="Es: 10:00 - 18:30")
if st.button("💾 Salva/Aggiorna Turno"):
    if nome_nuovo_turno.strip() != "" and orario_nuovo_turno.strip() != "":
        st.session_state.orari_turni[nome_nuovo_turno.strip()] = orario_nuovo_turno.strip()
        salva_dati()
        st.rerun()

st.divider()

# --- SEZIONE B: ANAGRAFICA STAFF ---
st.header("👤 B. Gestione Anagrafica Staff")
col_ins1, col_ins2, col_ins3 = st.columns(3)
with col_ins1: nuovo_nome = st.text_input("Nome e Cognome", placeholder="Es: Pippo de Pippis")
with col_ins2: nuova_cat = st.selectbox("Dipartimento / Ruolo", ["Cucina", "Pizzeria", "Pasta", "Breakfast", "Limpieza"])
with col_ins3: nuove_ore = st.number_input("Ore Contrattuali", min_value=1, max_value=60, value=40)

if st.button("➕ Aggiungi Dipendente"):
    if nuovo_nome.strip() != "":
        st.session_state.staff.append({"Nome": nuovo_nome.strip(), "Categoria": nuova_cat, "Ore": nuove_ore})
        salva_dati()
        st.rerun()

st.subheader("📋 Elenco della Brigata in Tabella")
df_staff = pd.DataFrame(st.session_state.staff)
st.dataframe(df_staff, width="stretch")

if len(st.session_state.staff) > 0:
    nomi_per_elimina = [d["Nome"] for d in st.session_state.staff]
    da_rimuovere = st.selectbox("Seleziona chi vuoi eliminare dalla brigata", ["---"] + nomi_per_elimina)
    if st.button("❌ Rimuovi Dipendente Selezionato"):
        if da_rimuovere != "---":
            st.session_state.staff = [d for d in st.session_state.staff if d["Nome"] != da_rimuovere]
            salva_dati()
            st.rerun()

if st.button("🗑️ Reset di Fabbrica (Ripristina brigata iniziale)", type="secondary"):
    if os.path.exists(FILE_DATI): os.remove(FILE_DATI)
    st.session_state.clear()
    st.rerun()

st.divider()

# --- SEZIONE C: VINCOLI MANUALI ---
st.header("⚠️ C. Esigenze Particolari e Modifiche Manuali")
col_v1, col_v2, col_v3 = st.columns(3)
with col_v1: giorno_vincolo = st.selectbox("Seleziona Giorno", ["Martedì", "Mercoledì", "Giovedì", "Venerdì", "Sabato", "Domenica"])
with col_v2: persona_vincolo = st.selectbox("Seleziona Persona", [d["Nome"] for d in st.session_state.staff])
with col_v3: turno_scelto = st.selectbox("Seleziona Turno / Stato", ["RIPOSO", "HOLIDAY"] + list(st.session_state.orari_turni.keys()))

if st.button("💾 Salva Vincolo"):
    if giorno_vincolo not in st.session_state.vincoli_manuali:
        st.session_state.vincoli_manuali[giorno_vincolo] = {}
    st.session_state.vincoli_manuali[giorno_vincolo][persona_vincolo] = turno_scelto
    salva_dati()
    st.rerun()

if len(st.session_state.vincoli_manuali) > 0:
    for g_k, p_d in list(st.session_state.vincoli_manuali.items()):
        for p_k, t_v in list(p_d.items()):
            st.write(f"• **{g_k}** - {p_k}: {t_v}")

st.divider()

# --- SEZIONE D: GENERATORE MATEMATICO (COMPLETAMENTE APPIATTITO SENZA FOR INTERNI) ---
st.header("🎲 D. Generazione Orario")
if st.button("🎲 CALCOLA TURNI BRIGATA", width="stretch"):
    g_lav = ["Martedì", "Mercoledì", "Giovedì", "Venerdì", "Sabato", "Domenica"]
    h_early = f"Early ({st.session_state.orari_turni.get('Early')})"
    h_split = f"Split ({st.session_state.orari_turni.get('Split')})"
    h_late = f"Late ({st.session_state.orari_turni.get('Late')})"
    h_pasta = f"Pasta ({st.session_state.orari_turni.get('Pasta')})"
    h_break = f"Breakfast ({st.session_state.orari_turni.get('Breakfast')})"
    h_limp_m = f"Mattina ({st.session_state.orari_turni.get('Limpieza M')})"
    h_limp_p = f"Pomeriggio ({st.session_state.orari_turni.get('Limpieza P')})"

    riposi_simone = random.sample(g_lav, 2)
    rip_c = random.choice(g_lav)
    rip_a = random.choice([x for x in g_lav if x != rip_c])
    rip_r = random.choice(g_lav)
    rip_p = random.choice([x for x in g_lav if x != rip_r])
    rip_ani = random.choice(g_lav)
    rip_ve = random.choice(g_lav)
    rip_va = random.choice([x for x in g_lav if x != rip_ve])

    ris_tab = {"Lunedì": {d["Nome"]: "CHIUSO" for d in st.session_state.staff}}

    # Generiamo i 6 giorni di lavoro uno per uno, in modo lineare
    for giorno in g_lav:
        g_turni = {}
        
        # Logica Simone, Christian, Antonio
        if giorno in riposi_simone:
            g_turni["Chef Simone"] = "RIPOSO"
            g_turni["Chef Christian"] = h_split if random.choice([True, False]) else h_late
            g_turni["Chef Antonio"] = h_late if g_turni["Chef Christian"] == h_split else h_split
        else:
            g_turni["Chef Simone"] = h_split
            g_turni["Chef Christian"] = "RIPOSO" if giorno == rip_c else (h_late if giorno == rip_a else (h_early if random.choice([True, False]) else h_late))
            g_turni["Chef Antonio"] = h_late if giorno == rip_c else ("RIPOSO" if giorno == rip_a else (h_late if g_turni["Chef Christian"] == h_early else h_early))

        # Logica Rocio e Pilar
        g_turni["Chef Rocio"] = "RIPOSO" if giorno == rip_r else h_pasta
        g_turni["Chef Pilar"] = h_break if giorno != rip_p else "RIPOSO"

        # Logica Lavaggio
        g_turni["Ani"] = "RIPOSO" if giorno == rip_ani else h_limp_m
        g_turni["Veronica"] = "RIPOSO" if giorno == rip_ve else h_limp_p
        g_turni["Vanesa"] = "RIPOSO" if giorno == rip_va else h_limp_p

        if giorno == rip_ani:
            if giorno == rip_ve: g_turni["Vanesa"] = h_limp_m + " [Copertura Ani]"
            elif giorno == rip_va: g_turni["Veronica"] = h_limp_m + " [Copertura Ani]"
            else:
                scelta_cop = "Veronica" if random.choice([True, False]) else "Vanesa"
                g_turni[scelta_cop] = h_limp_m + " [Copertura Ani]"

        # Copertura per chiunque altro aggiunto a mano
        for d in st.session_state.staff:
            if d["Nome"] not in g_turni:
                g_turni[d["Nome"]] = h_late if d["Categoria"] in ["Cucina", "Pizzeria"] else (h_pasta if d["Categoria"] == "Pasta" else h_limp_p)

        # Applicazione Vincoli Manuali
        if giorno in st.session_state.vincoli_manuali:
            for p_n, t_f in st.session_state.vincoli_manuali[giorno].items():
                if p_n in g_turni:
                    g_turni[p_n] = f"⚠️ {t_f}"

        ris_tab[giorno] = g_turni

    st.session_state.df_turni = pd.DataFrame(ris_tab)
    st.rerun()

# --- BLOCCO VISUALIZZAZIONE COMPLETAMENTE ESTERNO E STABILE ---
if st.session_state.df_turni is not None:
    st.subheader("📋 Tabellone Orari Settimanale Generato")
    st.dataframe(st.session_state.df_turni, width="stretch")
    
    if st.button("🔒 CONFERMA ORARIO SETTIMANALE"):
        st.session_state.vincoli_manuali = {}  
        st.session_state.df_turni = None
        salva_dati()  
        st.success("🎉 Orario confermato e vincoli azzerati!")
        st.rerun()
        
    html_table = st.session_state.df_turni.to_html(classes='table')
    html_completo = f"<html><body><h2>🔴 NUNO'S @ THE EXPRESS</h2>{html_table}</body></html>"
    st.header("📲 Esporta")
    st.download_button(label="📸 SCARICA IMMAGINE PER WHATSAPP", data=html_completo, file_name="turni_nunos_whatsapp.html", mime="text/html", width="stretch")

