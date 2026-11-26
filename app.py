# ═══════════════════════════════════════════════════════════════
# 🎉 CONVIVENCIA IMAC 2026 — Aportes por pareja
# Imagenología Compleja (TME-MIF 424) · Universidad de Valparaíso
# Streamlit + Notion · Marco Hospital Hawk · Optimizada para móvil
# Basada en party-uam (Convivencia Fin UAM UV, junio 2026)
# ═══════════════════════════════════════════════════════════════

import streamlit as st
import requests
import pandas as pd

# ───────────────────────────────────────────────────────────────
# 1) SECRETOS (se pegan en Streamlit Cloud → Settings → Secrets)
# ───────────────────────────────────────────────────────────────
try:
    NOTION_TOKEN = st.secrets["NOTION_TOKEN"]
    DB_ID = st.secrets["DB_CONVIVENCIA_ID"]
except KeyError as e:
    st.error(f"❌ Falta el secreto {e}. Revisa Settings → Secrets en Streamlit Cloud.")
    st.stop()

HEADERS = {
    "Authorization": f"Bearer {NOTION_TOKEN}",
    "Content-Type": "application/json",
    "Notion-Version": "2022-06-28",
}
API_TIMEOUT = 12

# ───────────────────────────────────────────────────────────────
# 2) DATOS DEL EVENTO + LISTA DE COMPRAS  (✏️ editar aquí)
# ───────────────────────────────────────────────────────────────
EVENTO_NOMBRE = "Convivencia de cierre · IMAC 2026"
EVENTO_FECHA = "Lunes 30 de noviembre · 11:00 h"
N_PERSONAS = 20   # 16 estudiantes + equipo docente

COMITES = [
    "Los Chupa Contraste",
    "Los Corte Fino",
    "DICOMpañeros",
    "Hiperintensos",
    "Docentes / Invitados",
]

# meta = cuánto se necesita en total; meta 0 = ítem libre (sin tope)
CATALOGO = {
    "🧂 Salado": {
        "color": "#ff9f43",
        "items": [
            {"item": "Papas fritas (bolsa familiar)", "meta": 3, "unidad": "Bolsas"},
            {"item": "Snacks surtidos (ramitas, suflés, nachos)", "meta": 3, "unidad": "Bolsas"},
            {"item": "Maní o mix de frutos secos", "meta": 2, "unidad": "Bolsas"},
        ],
    },
    "🍰 Dulce": {
        "color": "#ff6b9d",
        "items": [
            {"item": "Galletas dulces (surtidas)", "meta": 3, "unidad": "Paquetes"},
        ],
    },
    "🥤 Bebestible": {
        "color": "#4fc3f7",
        "items": [
            {"item": "Bebida 3L normal", "meta": 2, "unidad": "Botellas"},
            {"item": "Bebida 3L Zero / Light", "meta": 2, "unidad": "Botellas"},
            {"item": "Jugo (caja 1-1,5L)", "meta": 3, "unidad": "Cajas"},
            {"item": "Agua mineral 1,5-2L", "meta": 2, "unidad": "Botellas"},
        ],
    },
    "🧻 Logística": {
        "color": "#b0bec5",
        "estricto": True,
        "items": [
            {"item": "Vasos (respaldo)", "meta": 20, "unidad": "Vasos"},
            {"item": "Platos o pocillos desechables", "meta": 20, "unidad": "Unidades"},
            {"item": "Servilletas (paquete)", "meta": 2, "unidad": "Paquetes"},
        ],
    },
    "🎁 Otros / Caseros": {
        "color": "#b388ff",
        "items": [
            {"item": "Queque o kuchen", "meta": 0, "unidad": "Unidades"},
            {"item": "Sándwiches / miga / empanaditas", "meta": 0, "unidad": "Bandejas"},
        ],
    },
}
UNIDADES = ["Bolsas", "Paquetes", "Botellas", "Cajas", "Vasos", "Litros", "Unidades", "Bandejas"]
OTRO = "✏️ Otro (especificar abajo)"

# ───────────────────────────────────────────────────────────────
# 3) ESTÉTICA HOSPITAL HAWK (oscuro clínico) + MÓVIL
# ───────────────────────────────────────────────────────────────
st.set_page_config(page_title="Convivencia IMAC 2026", page_icon="🎉", layout="wide")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Rajdhani:wght@500;600;700&family=Inter:wght@400;600&display=swap');
html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
.stApp { background: radial-gradient(circle at 15% 0%, #0d2530 0%, #081419 55%, #050b0e 100%); color:#e3eef2; }
h1, h2, h3 { font-family:'Rajdhani', sans-serif !important; letter-spacing:.5px; }
.block-container { padding-top: 2rem; max-width: 1100px; }

.hero { display:flex; flex-wrap:wrap; align-items:center; gap:20px; padding:20px 24px; margin-bottom:8px;
  border:1px solid rgba(38,198,218,.35); border-radius:16px;
  background:linear-gradient(135deg, rgba(0,121,107,.30), rgba(38,198,218,.08));
  box-shadow:0 0 26px rgba(38,198,218,.15); }
.emblem { flex:0 0 auto; width:92px; height:92px; border-radius:22px; display:flex; align-items:center;
  justify-content:center; font-size:3rem; margin:0 auto;
  background:linear-gradient(135deg,#00897b,#26c6da); box-shadow:0 0 22px rgba(38,198,218,.45); }
.hero-text { flex:1 1 240px; min-width:0; }
.hero-text .tag { font-family:'Rajdhani'; font-weight:700; color:#4dd0e1; font-size:.85rem; letter-spacing:2px; }
.hero-text h1 { color:#e0f7fa; margin:2px 0 6px 0; font-size:1.8rem; }
.hero-text p { margin:2px 0; color:#b2dfdb; }

.banner { margin:14px 0 18px 0; padding:16px 20px; border-radius:14px; text-align:center;
  background:linear-gradient(135deg, rgba(102,187,106,.18), rgba(38,198,218,.08));
  border:1px dashed rgba(129,199,132,.7); }
.banner .big { font-family:'Rajdhani'; font-weight:700; font-size:1.35rem; color:#a5d6a7; }
.banner .sub { color:#c8e6c9; font-size:.95rem; margin-top:4px; }

.panel-grid { display:grid; grid-template-columns:repeat(auto-fit, minmax(300px, 1fr)); gap:14px; }
.card { border:1px solid rgba(255,255,255,.08); border-radius:14px; padding:14px 18px; background:rgba(255,255,255,.03); }
.cat-head { font-family:'Rajdhani'; font-weight:700; font-size:1.15rem; margin-bottom:6px; }
.item-row { display:flex; justify-content:space-between; gap:8px; margin:8px 0 2px 0; font-size:.92rem; }
.item-row .val { white-space:nowrap; }
.bar-wrap { background:rgba(255,255,255,.07); border-radius:8px; height:13px; overflow:hidden; margin:3px 0 8px 0; }
.bar-fill { height:100%; border-radius:8px; }
.small { color:#90a4ae; font-size:.8rem; }
.need { color:#ffd54f; font-weight:700; }
.ok { color:#69f0ae; font-weight:700; }
.estricto-tag { background:rgba(255,82,82,.15); border:1px solid rgba(255,82,82,.5); color:#ff8a80;
  border-radius:12px; padding:1px 9px; font-size:.7rem; font-weight:700; margin-left:8px; }
.libre-tag { color:#b388ff; font-weight:700; }

.stButton>button, .stFormSubmitButton>button { background:linear-gradient(135deg,#00897b,#26c6da); color:#04141a;
  font-weight:700; border:none; border-radius:10px; padding:.55rem 1rem; width:100%; }

@media (max-width: 640px) {
  .block-container { padding-left:.6rem; padding-right:.6rem; padding-top:1rem; }
  .hero { justify-content:center; text-align:center; padding:16px; }
  .hero-text h1 { font-size:1.35rem; }
  .banner .big { font-size:1.1rem; }
}
</style>
""", unsafe_allow_html=True)

# ───────────────────────────────────────────────────────────────
# 4) FUNCIONES PARA LEER Y ESCRIBIR EN NOTION
# ───────────────────────────────────────────────────────────────
def _txt(p, name):
    arr = (p.get(name) or {}).get("rich_text") or []
    return arr[0]["plain_text"] if arr else ""

def _title(p, name):
    arr = (p.get(name) or {}).get("title") or []
    return arr[0]["plain_text"] if arr else ""

def _select(p, name):
    v = (p.get(name) or {}).get("select")
    return v["name"] if v else ""

def _num(p, name):
    v = (p.get(name) or {}).get("number")
    return v if v is not None else 0

@st.cache_data(ttl=30)   # se refresca solo cada 30 s
def cargar_aportes():
    url = f"https://api.notion.com/v1/databases/{DB_ID}/query"
    rows, cursor = [], None
    try:
        while True:
            payload = {"page_size": 100}
            if cursor:
                payload["start_cursor"] = cursor
            res = requests.post(url, headers=HEADERS, json=payload, timeout=API_TIMEOUT)
            if res.status_code != 200:
                st.warning("⚠️ No pude leer la base de Notion. Revisa el token y que la base esté conectada a la integración.")
                break
            data = res.json()
            for r in data.get("results", []):
                p = r["properties"]
                i1, i2 = _txt(p, "Integrante 1"), _txt(p, "Integrante 2")
                rows.append({
                    "Aporte": _title(p, "Aporte"),
                    "Categoría": _select(p, "Categoría"),
                    "Cantidad": _num(p, "Cantidad"),
                    "Unidad": _select(p, "Unidad"),
                    "Pareja": f"{i1} & {i2}" if i2 else i1,
                    "Comités": " / ".join(sorted({c for c in (_select(p, "Comité 1"), _select(p, "Comité 2")) if c})),
                    "Estado": _select(p, "Estado"),
                    "Notas": _txt(p, "Notas"),
                })
            if data.get("has_more"):
                cursor = data.get("next_cursor")
            else:
                break
    except Exception as e:
        st.warning(f"⚠️ Error de conexión con Notion: {e}")
    return pd.DataFrame(rows)

def _rt(texto):
    return {"rich_text": [{"text": {"content": str(texto)[:1900]}}]}

def registrar_aporte(aporte, categoria, cantidad, unidad, int1, com1, int2, com2, notas):
    props = {
        "Aporte":       {"title": [{"text": {"content": str(aporte)[:200]}}]},
        "Categoría":    {"select": {"name": categoria}},
        "Cantidad":     {"number": float(cantidad)},
        "Unidad":       {"select": {"name": unidad}},
        "Integrante 1": _rt(int1),
        "Comité 1":     {"select": {"name": com1}},
        "Integrante 2": _rt(int2),
        "Comité 2":     {"select": {"name": com2}},
        "Estado":       {"select": {"name": "Comprometido"}},
    }
    if notas:
        props["Notas"] = _rt(notas)
    payload = {"parent": {"database_id": DB_ID}, "properties": props}
    try:
        res = requests.post("https://api.notion.com/v1/pages", headers=HEADERS, json=payload, timeout=API_TIMEOUT)
        return res.status_code == 200
    except Exception:
        return False

def suma_item(df, categoria, item):
    if df.empty:
        return 0.0
    return float(df[(df["Categoría"] == categoria) & (df["Aporte"] == item)]["Cantidad"].sum())

# ───────────────────────────────────────────────────────────────
# 5) CABECERA
# ───────────────────────────────────────────────────────────────
st.markdown(f"""
<div class="hero">
  <div class="emblem">🏥</div>
  <div class="hero-text">
    <div class="tag">HOSPITAL HAWK · IMAGENOLOGÍA COMPLEJA</div>
    <h1>🎉 {EVENTO_NOMBRE}</h1>
    <p>📅 <b>{EVENTO_FECHA}</b></p>
    <p>👥 Lista calculada para <b>~{N_PERSONAS} personas</b>.
       Anótense <b>en parejas</b> (pueden ser de distintos comités).</p>
    <p class="small">Turno de cierre: el equipo de guardia se encarga del abastecimiento. 🚫 Sin alcohol.</p>
  </div>
</div>
<div class="banner">
  <div class="big">♻️ Trae tu propio vaso o taza</div>
  <div class="sub">Menos desechables. Los vasos del listado son solo de respaldo.</div>
</div>
""", unsafe_allow_html=True)

df = cargar_aportes()

# ───────────────────────────────────────────────────────────────
# 6) PANEL EN VIVO: cuánto falta de cada cosa
# ───────────────────────────────────────────────────────────────
st.markdown("## 📊 Inventario de la convivencia, en vivo")

faltantes = []
html = '<div class="panel-grid">'
for cat, conf in CATALOGO.items():
    estricto = conf.get("estricto", False)
    html += f'<div class="card"><div class="cat-head">{cat}{"<span class=estricto-tag>PRIORIDAD</span>" if estricto else ""}</div>'
    for it in conf["items"]:
        tengo, meta = suma_item(df, cat, it["item"]), it["meta"]
        if meta == 0:
            html += (f'<div class="item-row"><span>{it["item"]}</span>'
                     f'<span class="val small">{tengo:g} {it["unidad"]} &nbsp;<span class="libre-tag">libre</span></span></div>')
            continue
        pct = min(100, int(tengo / meta * 100))
        falta = max(0, meta - tengo)
        if falta > 0:
            faltantes.append((estricto, falta, it["item"], it["unidad"]))
        estado = '<span class="ok">✓</span>' if falta <= 0 else f'<span class="need">faltan {falta:g}</span>'
        html += (f'<div class="item-row"><span>{it["item"]}</span>'
                 f'<span class="val small">{tengo:g}/{meta:g} {it["unidad"]} &nbsp;{estado}</span></div>'
                 f'<div class="bar-wrap"><div class="bar-fill" style="width:{pct}%;background:{conf["color"]};"></div></div>')
    html += "</div>"
html += "</div>"
st.markdown(html, unsafe_allow_html=True)

if faltantes:
    faltantes.sort(reverse=True)   # primero logística, luego lo que más falta
    _, falta, item, unidad = faltantes[0]
    st.info(f"🩺 **Triage del inventario:** lo más urgente es **{item}** (faltan {falta:g} {unidad}).")
elif not df.empty:
    st.success("✅ **Inventario completo.** ¡Gracias, equipo! Nos vemos el lunes 🎉")

# ───────────────────────────────────────────────────────────────
# 7) FORMULARIO DE INSCRIPCIÓN (pareja)
# ───────────────────────────────────────────────────────────────
st.markdown("## 📝 Anoten su aporte")
st.caption("Pónganse de acuerdo en pareja y registren **una sola vez** lo que traerán. Miren el inventario de arriba antes de elegir.")

c1, c2 = st.columns(2)
with c1:
    categoria = st.selectbox("Categoría", list(CATALOGO.keys()), key="cat_sel")
with c2:
    item_sel = st.selectbox("¿Qué traerán?", [it["item"] for it in CATALOGO[categoria]["items"]] + [OTRO], key="item_sel")

unidad_def = next((it["unidad"] for it in CATALOGO[categoria]["items"] if it["item"] == item_sel), "Unidades")

with st.form("form_aporte", clear_on_submit=True):
    st.markdown("**Integrantes de la pareja**")
    p1, p2 = st.columns(2)
    with p1:
        int1 = st.text_input("Integrante 1 (nombre y apellido)")
        com1 = st.selectbox("Comité de integrante 1", COMITES, key="c1")
    with p2:
        int2 = st.text_input("Integrante 2 (nombre y apellido)")
        com2 = st.selectbox("Comité de integrante 2", COMITES, key="c2")

    f1, f2 = st.columns(2)
    with f1:
        cantidad = st.number_input("Cantidad", min_value=1.0, value=1.0, step=1.0)
    with f2:
        unidad = st.selectbox("Unidad", UNIDADES, index=UNIDADES.index(unidad_def))
    otro_detalle = st.text_input("Si eligieron 'Otro', escriban qué traerán", placeholder="Ej: brownies caseros")
    notas = st.text_area("Notas (opcional)", placeholder="Sabor, si es vegano/sin gluten, etc.")
    enviado = st.form_submit_button("✅ Registrar aporte")

    if enviado:
        aporte = otro_detalle.strip() if item_sel == OTRO else item_sel
        if not int1.strip() or not int2.strip():
            st.error("⚠️ Faltan nombres: el registro es en pareja, completen ambos integrantes.")
        elif int1.strip().casefold() == int2.strip().casefold():
            st.error("⚠️ Los dos integrantes no pueden ser la misma persona.")
        elif not aporte:
            st.error("⚠️ Escriban qué traerán en el campo 'Otro'.")
        elif registrar_aporte(aporte, categoria, cantidad, unidad, int1.strip(), com1, int2.strip(), com2, notas.strip()):
            st.cache_data.clear()
            st.success(f"🎉 ¡Listo, {int1.strip()} y {int2.strip()}! Quedaron con {cantidad:g} {unidad} de {aporte}.")
            st.balloons()
        else:
            st.error("❌ No se pudo guardar. Intenten de nuevo en unos segundos.")

# ───────────────────────────────────────────────────────────────
# 8) LISTADO DE APORTES
# ───────────────────────────────────────────────────────────────
st.markdown("## 📋 Aportes registrados")
df = cargar_aportes()
if df.empty:
    st.caption("Aún no hay aportes. ¡Sean la primera pareja! ⚡")
else:
    st.caption(f"{len(df)} aporte(s) registrado(s).")
    st.dataframe(df[["Aporte", "Cantidad", "Unidad", "Pareja", "Comités", "Categoría"]]
                 .sort_values(["Categoría", "Aporte"]),
                 hide_index=True, width="stretch")

st.divider()
if st.button("🔄 Actualizar"):
    st.cache_data.clear()
    st.rerun()
st.caption("Datos en vivo desde Notion · IMAC 2026 · Hospital Hawk")
