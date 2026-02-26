import streamlit as st
import pandas as pd
import urllib.parse
from datetime import datetime

# Configuración de la página
st.set_page_config(page_title="Tu Tienda MVP", page_icon="🛒", layout="centered")

# --- ESTADOS DE SESIÓN ---
# Forzamos actualización de precios según la última solicitud
st.session_state.inventory = [
    {"id": 1, "nombre": "Leche Entera", "precio": 16.20, "categoria": "Lácteos", "icono": "🥛"},
    {"id": 2, "nombre": "Pan Tajado", "precio": 21.50, "categoria": "Panadería", "icono": "🍞"},
    {"id": 3, "nombre": "Huevos x12", "precio": 15.00, "categoria": "Abarrotes", "icono": "🥚"},
    {"id": 4, "nombre": "Café 250g", "precio": 36.50, "categoria": "Bebidas", "icono": "☕"},
    {"id": 5, "nombre": "Aceite Vegetal", "precio": 18.20, "categoria": "Abarrotes", "icono": "🍾"},
    {"id": 6, "nombre": "Arroz 1kg", "precio": 7.80, "categoria": "Abarrotes", "icono": "🌾"},
]

if 'history' not in st.session_state:
    st.session_state.history = [4, 4, 4, 2, 2]

if 'cart' not in st.session_state:
    st.session_state.cart = []

if 'view' not in st.session_state:
    st.session_state.view = 'store'  # 'store' o 'whatsapp'

if 'entrega' not in st.session_state:
    st.session_state.entrega = "Recoger en Local 🏃"

if 'direccion' not in st.session_state:
    st.session_state.direccion = ""

# ... (CSS section remains the same) ...
# (Skipping to line 201 in the actual replacement call for the UI parts)

# --- DISEÑO CSS (Fondo Blanco y Botones Aqua) ---
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600&display=swap');
    
    /* --- CONFIGURACIÓN DARK MODE --- */
    .main { background-color: #000000; }
    html, body, [class*="css"], .stApp {
        font-family: 'Outfit', sans-serif;
        color: #FFFFFF !important;
        background-color: #000000;
    }

    /* Títulos y Párrafos */
    h1, h2, h3, p, span, label, .stMarkdown {
        color: #FFFFFF !important;
    }

    /* Estilo para items del catálogo */
    .product-box {
        background: #111111;
        padding: 15px;
        border-radius: 12px;
        border: 1px solid #333333;
        margin-bottom: 10px;
    }

    /* --- BOTONES RECOMENDADOS (Fucsia) --- */
    .stButton > button[kind="primary"] {
        background-color: #FF00FF !important;
        color: #FFFFFF !important;
        border: none !important;
        box-shadow: 0 4px 0 #cc00cc !important;
    }
    .stButton > button[kind="primary"]:hover {
        background-color: #e600e6 !important;
        box-shadow: 0 2px 0 #cc00cc !important;
    }

    /* --- BOTONES CATÁLOGO (Verde Limón) --- */
    .stButton > button[kind="secondary"] {
        background-color: #32CD32 !important;
        color: #000000 !important;
        border: 1px solid #2eb82e !important;
        box-shadow: 0 4px 0 #248f24 !important;
    }
    .stButton > button[kind="secondary"]:hover {
        background-color: #39e639 !important;
        box-shadow: 0 2px 0 #248f24 !important;
    }

    /* Forzar visibilidad del texto en botones */
    .stButton > button p {
        font-weight: 700 !important;
    }

    /* --- FIX PARA TOAST (POPUP) --- */
    div[data-testid="stToast"] {
        background-color: #222222 !important;
        color: #FFFFFF !important;
        border: 1px solid #32CD32 !important;
        border-radius: 10px !important;
    }
    div[data-testid="stToast"] [data-testid="stMarkdownContainer"] p {
        color: #FFFFFF !important;
    }

    /* Simulación WhatsApp - Versión Dark */
    .wa-screen {
        background-color: #0d1418;
        background-image: url('https://user-images.githubusercontent.com/15075759/28719144-86dc0f70-73b1-11e7-911d-60d70fcded21.png');
        background-size: cover;
        padding: 20px;
        border-radius: 20px;
        min-height: 500px;
        border: 1px solid #333;
    }
    .wa-bubble {
        background-color: #056162;
        color: #FFFFFF;
        padding: 12px 18px;
        border-radius: 12px 0 12px 12px;
        max-width: 85%;
        margin-left: auto;
        font-size: 0.95rem;
        box-shadow: 0 2px 5px rgba(0,0,0,0.4);
    }
    .wa-header {
        background: #075e54;
        padding: 15px;
        border-radius: 15px 15px 0 0;
        display: flex;
        align-items: center;
        gap: 15px;
    }

    /* Acabado del Carrito */
    .total-price-tag {
        font-size: 1.8rem;
        font-weight: 800;
        color: #32CD32 !important;
        text-align: center;
        padding: 20px 0;
    }

    /* Ajuste para inputs en Dark Mode */
    .stTextInput>div>div>input {
        background-color: #1a1a1a !important;
        color: #FFFFFF !important;
        border: 1px solid #333333 !important;
    }
    </style>
""", unsafe_allow_html=True)

# --- FUNCIONES ---
def generar_texto_pedido():
    total = sum(item['precio'] for item in st.session_state.cart)
    mensaje = f"👋 *¡Nuevo Pedido - Tu Tienda!*\n\n"
    mensaje += "📝 *Detalle del pedido:*\n"
    for item in st.session_state.cart:
        mensaje += f"- {item['nombre']} (Q{item['precio']:.2f})\n"
    mensaje += f"\n💰 *Total: Q{total:.2f}*"
    mensaje += f"\n🚚 *Entrega:* {st.session_state.entrega}"
    if st.session_state.entrega == "A Domicilio 🏠" and st.session_state.direccion:
        mensaje += f"\n📍 *Dir:* {st.session_state.direccion}"
    return mensaje

# --- LÓGICA DE VISTAS ---

# 1. VISTA: SIMULACIÓN WHATSAPP
if st.session_state.view == 'whatsapp':
    st.title("📲 Pedido Enviado")
    if st.button("⬅️ Volver a la Tienda"):
        st.session_state.view = 'store'
        st.session_state.cart = [] 
        st.rerun()

    mensaje_html = generar_texto_pedido().replace('\n', '<br>')
    hora_actual = datetime.now().strftime('%H:%M')

    st.markdown(f"""
        <div class="wa-screen">
            <div class="wa-header">
                <div style="width: 45px; height: 45px; background: #25d366; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 20px;">🏪</div>
                <div>
                    <strong style="color: white; font-size: 1.1rem;">Vendedor Tienda</strong><br>
                    <small style="color: #cfd8dc;">En línea</small>
                </div>
            </div>
            <div style="padding: 30px 0;">
                <div class="wa-bubble">
                    {mensaje_html}
                    <div style="text-align: right; font-size: 0.7rem; color: #b0bec5; margin-top: 5px;">
                        {hora_actual} ✔️✔️
                    </div>
                </div>
            </div>
        </div>
    """, unsafe_allow_html=True)
    st.success("¡Tu pedido ha sido procesado con éxito!")
    st.stop()

# 2. VISTA: TIENDA
st.title("🏪 Tu Tienda MVP")
st.write("Selecciona tus productos favoritos.")

# --- SECCIÓN: RECOMENDADOS (Siempre visible arriba) ---
st.subheader("⭐ Recomendados")
rec_ids = pd.Series(st.session_state.history).value_counts().index[:2]
cols_rec = st.columns(2)
for i, r_id in enumerate(rec_ids):
    item = next(x for x in st.session_state.inventory if x['id'] == r_id)
    with cols_rec[i]:
        if st.button(f"{item['icono']} {item['nombre']}\nQ{item['precio']:.2f}", key=f"rec_{i}", use_container_width=True, type="primary"):
            st.session_state.cart.append(item)
            st.toast(f"Añadido: {item['nombre']}")

# --- SECCIÓN: CATÁLOGO (Siempre visible) ---
st.subheader("📦 Catálogo de Productos")
for prod in st.session_state.inventory:
    with st.container():
        col1, col2 = st.columns([4, 1.2])
        with col1:
            st.markdown(f"**{prod['icono']} {prod['nombre']}** - <span style='color: #32CD32; font-weight: bold;'>Q{prod['precio']:.2f}</span>", unsafe_allow_html=True)
        with col2:
            if st.button("Añadir", key=f"cat_{prod['id']}", use_container_width=True, type="secondary"):
                st.session_state.cart.append(prod)
                st.toast(f"Añadido: {prod['nombre']}")
    st.divider()

# --- SECCIÓN: CARRITO Y PAGO (Solo abajo si hay items) ---
if len(st.session_state.cart) > 0:
    st.markdown("---")
    st.header("🛒 Tu Pedido")
    
    # Lista resumida
    for item in st.session_state.cart:
        st.markdown(f"• {item['nombre']} - <span style='color: #32CD32;'>**Q{item['precio']:.2f}**</span>", unsafe_allow_html=True)
    
    total = sum(item['precio'] for item in st.session_state.cart)
    st.markdown(f"<div class='total-price-tag'>TOTAL: Q{total:.2f}</div>", unsafe_allow_html=True)

    # Entrega
    st.write("**📍 Método de entrega:**")
    c1, c2 = st.columns(2)
    
    if c1.button("🏃 Recoger en Tienda", use_container_width=True, type="primary"):
        st.session_state.entrega = "Recoger en Local 🏃"
        
    if c2.button("🏠 A Domicilio", use_container_width=True, type="primary"):
        st.session_state.entrega = "A Domicilio 🏠"

    if st.session_state.entrega == "A Domicilio 🏠":
        st.session_state.direccion = st.text_input("📍 Dirección de entrega:", value=st.session_state.direccion, key="dir_input")

    # SECCIÓN DE PAGO (Visible, sin expander)
    st.markdown("### 💳 Información de Pago")
    st.info("Paso final: Ingresa los datos para procesar el pedido (Simulación).")
    
    col_pay1, col_pay2 = st.columns([2, 1])
    with col_pay1:
        n_tarjeta = st.text_input("Número de Tarjeta", placeholder="xxxx xxxx xxxx xxxx", key="card_num_final")
    with col_pay2:
        exp = st.text_input("Fecha Exp.", placeholder="MM/YY", key="card_exp_final")
    
    cvv = st.text_input("CVV", type="password", placeholder="***", key="card_cvv_final")
    
    # Botón FINAL
    st.divider()
    if st.button("🚀 ENVIAR PEDIDO POR WHATSAPP", use_container_width=True, type="primary"):
        if st.session_state.entrega == "A Domicilio 🏠" and not st.session_state.direccion:
            st.error("Por favor, ingresa tu dirección.")
        else:
            st.session_state.view = 'whatsapp'
            st.rerun()
    
    if st.button("🗑️ Vaciar Carrito"):
        st.session_state.cart = []
        st.rerun()
else:
    st.info("Agrega productos arriba para ver tu pedido aquí.")
