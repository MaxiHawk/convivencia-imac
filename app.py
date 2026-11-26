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
        "color": "#f0a04b",
        "items": [
            {"item": "Papas fritas (bolsa familiar)", "meta": 3, "unidad": "Bolsas"},
            {"item": "Snacks surtidos (ramitas, suflés, nachos)", "meta": 3, "unidad": "Bolsas"},
            {"item": "Maní o mix de frutos secos", "meta": 2, "unidad": "Bolsas"},
        ],
    },
    "🍰 Dulce": {
        "color": "#e9799f",
        "items": [
            {"item": "Galletas dulces (surtidas)", "meta": 3, "unidad": "Paquetes"},
        ],
    },
    "🥤 Bebestible": {
        "color": "#1aa3dc",
        "items": [
            {"item": "Bebida 3L normal", "meta": 2, "unidad": "Botellas"},
            {"item": "Bebida 3L Zero / Light", "meta": 2, "unidad": "Botellas"},
            {"item": "Jugo (caja 1-1,5L)", "meta": 3, "unidad": "Cajas"},
            {"item": "Agua mineral 1,5-2L", "meta": 2, "unidad": "Botellas"},
        ],
    },
    "🧻 Logística": {
        "color": "#17406b",
        "estricto": True,
        "items": [
            {"item": "Vasos (respaldo)", "meta": 20, "unidad": "Vasos"},
            {"item": "Platos o pocillos desechables", "meta": 20, "unidad": "Unidades"},
            {"item": "Servilletas (paquete)", "meta": 2, "unidad": "Paquetes"},
        ],
    },
    "🎁 Otros / Caseros": {
        "color": "#8e73d6",
        "items": [
            {"item": "Queque o kuchen", "meta": 0, "unidad": "Unidades"},
            {"item": "Sándwiches / miga / empanaditas", "meta": 0, "unidad": "Bandejas"},
        ],
    },
}
UNIDADES = ["Bolsas", "Paquetes", "Botellas", "Cajas", "Vasos", "Litros", "Unidades", "Bandejas"]
OTRO = "✏️ Otro (especificar abajo)"

# ───────────────────────────────────────────────────────────────
# 3) ESTÉTICA HOSPITAL HAWK (claro clínico: celeste + azul marino) + MÓVIL
#    Fuente: Montserrat (como el logo del banner)
# ───────────────────────────────────────────────────────────────
BANNER_IMG = "assets/banner.jpg"   # banner Hospital Hawk (subir a la carpeta assets)

st.set_page_config(page_title="Convivencia IMAC 2026 · Hospital Hawk", page_icon="🏥", layout="wide")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Montserrat:wght@400;500;600;700;800;900&display=swap');
:root { --celeste:#1aa3dc; --celeste-claro:#d9ecf8; --marino:#17406b; --fondo:#eef5fb; --texto:#23384f; }
html, body, [class*="css"], .stApp, input, textarea, button, select { font-family:'Montserrat', sans-serif !important; }
.stApp { background:linear-gradient(180deg,#f4f9fd 0%,var(--fondo) 100%); color:var(--texto); }
h1, h2, h3 { font-family:'Montserrat', sans-serif !important; font-weight:800 !important; color:var(--marino) !important; }
.block-container { padding-top:3rem; max-width:1100px; }
[data-testid="stImage"] img { border-radius:16px; box-shadow:0 6px 24px rgba(23,64,107,.12); }

.banner-img img { border-radius:16px; box-shadow:0 6px 24px rgba(23,64,107,.12); }

.evento { display:flex; flex-wrap:wrap; align-items:center; gap:14px 28px; margin:14px 0 8px 0; padding:16px 22px;
  background:#fff; border-radius:16px; border-left:6px solid var(--celeste); box-shadow:0 4px 18px rgba(23,64,107,.08); }
.evento .pill { background:var(--celeste); color:#fff; font-weight:800; border-radius:999px; padding:6px 16px; font-size:.95rem; white-space:nowrap; }
.evento h1 { margin:0; font-size:1.6rem; }
.evento p { margin:2px 0; font-size:.95rem; }
.muted { color:#5d7189; font-size:.82rem; }

.eco { margin:12px 0 20px 0; padding:12px 18px; border-radius:14px; text-align:center;
  background:#e6f6ee; border:1px dashed #4caf7d; color:#1e6b45; font-weight:600; }

.panel-grid { display:grid; grid-template-columns:repeat(auto-fit, minmax(300px, 1fr)); gap:14px; }
.card { background:#fff; border-radius:14px; padding:14px 18px; box-shadow:0 3px 14px rgba(23,64,107,.07); border-top:4px solid var(--celeste); }
.cat-head { font-weight:800; font-size:1.05rem; color:var(--marino); margin-bottom:6px; }
.item-row { display:flex; justify-content:space-between; gap:8px; margin:8px 0 2px 0; font-size:.88rem; }
.item-row .val { white-space:nowrap; }
.bar-wrap { background:var(--celeste-claro); border-radius:8px; height:11px; overflow:hidden; margin:3px 0 8px 0; }
.bar-fill { height:100%; border-radius:8px; }
.small { color:#5d7189; font-size:.78rem; }
.need { color:#d9822b; font-weight:800; }
.ok { color:#2e9d62; font-weight:800; }
.estricto-tag { background:#fdecea; border:1px solid #f19a91; color:#c0392b; border-radius:12px; padding:1px 9px; font-size:.68rem; font-weight:800; margin-left:8px; }
.libre-tag { color:#7a5cc4; font-weight:800; }

.stButton>button, .stFormSubmitButton>button { background:var(--celeste); color:#fff; font-weight:800; border:none;
  border-radius:999px; padding:.6rem 1rem; width:100%; }
.stButton>button:hover, .stFormSubmitButton>button:hover { background:var(--marino); color:#fff; }
[data-testid="stForm"] { background:#fff; border-radius:16px; border:1px solid #d6e6f3; }

@media (max-width: 640px) {
  .block-container { padding-left:.6rem; padding-right:.6rem; padding-top:2.6rem; }
  h2 { font-size:1.3rem !important; }
  .evento { padding:14px; } .evento h1 { font-size:1.25rem; }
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
# 5) CABECERA: banner Hospital Hawk + datos del evento
# ───────────────────────────────────────────────────────────────
import os
if os.path.exists(BANNER_IMG):
    st.image(BANNER_IMG, width="stretch")

st.markdown(f"""
<div class="evento">
  <span class="pill">🎉 {EVENTO_FECHA}</span>
  <div>
    <h1>{EVENTO_NOMBRE}</h1>
    <p>👥 Lista calculada para <b>~{N_PERSONAS} personas</b>. Anótense <b>en parejas</b> (pueden ser de distintos comités).</p>
    <p class="muted">Imagenología Compleja · Hospital Hawk — ¡divirtiéndonos mientras cerramos el semestre! 🚫 Sin alcohol.</p>
  </div>
</div>
<div class="eco">♻️ Trae tu propio vaso o taza · los vasos del listado son solo de respaldo</div>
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
if "msg_ok" in st.session_state:   # mensaje de éxito tras registrar (sobrevive a la recarga)
    st.success(st.session_state.pop("msg_ok"))
    st.balloons()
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
            # Guardamos el mensaje y recargamos para que el inventario de arriba se actualice al tiro
            st.session_state["msg_ok"] = f"🎉 ¡Listo, {int1.strip()} y {int2.strip()}! Quedaron con {cantidad:g} {unidad} de {aporte}."
            st.rerun()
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
