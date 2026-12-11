"""Linear Algebra Project
Linear Algebra Final Project - Indigo & Sapphire theme + OpenStreetMap Folium Routing
"""
import io
import math
from itertools import islice

import folium
import networkx as nx
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import requests
import streamlit as st
from PIL import Image, ImageDraw
from streamlit_folium import st_folium

st.set_page_config(layout="wide", page_title="Java Logistics & Spatial Intelligence Studio",
                   page_icon="🧭", initial_sidebar_state="collapsed")

# ----------------------------------------------------------------------
# PALETTE
# ----------------------------------------------------------------------
INK, INDIGO, SAPPHIRE, CYAN = "#0F172A", "#4338CA", "#2563EB", "#06B6D4"
VIOLET, EMERALD, ROSE, SLATE = "#7C3AED", "#10B981", "#E11D48", "#94A3B8"

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;600;700;800&display=swap');
:root{color-scheme:light}
html,body,.stApp,button,input,textarea{font-family:'Plus Jakarta Sans','Segoe UI',sans-serif}
.stApp,[data-testid="stAppViewContainer"]{
  background:radial-gradient(1200px 520px at 8% -10%,#C7D2FE 0%,rgba(199,210,254,0) 60%),
             radial-gradient(900px 480px at 100% 0%,#BAE6FD 0%,rgba(186,230,253,0) 55%),#EEF2FF !important;
  color:#0F172A}
[data-testid="stHeader"]{background:transparent !important}
footer,#MainMenu{visibility:hidden}
.block-container{padding-top:1.3rem;padding-bottom:3rem;max-width:1420px}
.stApp p,.stApp li,.stApp label{color:#0F172A}
.stApp h1,.stApp h2,.stApp h3,.stApp h4{color:#0B1120 !important;font-weight:800 !important;letter-spacing:-.01em}
[data-testid="stWidgetLabel"] p{color:#1E293B !important;font-weight:700 !important;font-size:.9rem !important}

/* inputs */
div[data-baseweb="select"]>div,div[data-baseweb="input"]>div,input{
  background:#fff !important;color:#0F172A !important;border-color:#A5B4FC !important;border-radius:10px !important}
div[data-baseweb="select"] span{color:#0F172A !important;font-weight:600}
ul[role="listbox"] li{background:#fff !important;color:#0F172A !important}
ul[role="listbox"] li:hover{background:#E0E7FF !important}

/* banner */
.studio-banner{position:relative;overflow:hidden;border-radius:20px;padding:1.6rem 2rem;margin-bottom:1.1rem;
  background:linear-gradient(120deg,#0B1020 0%,#312E81 38%,#4338CA 62%,#2563EB 100%);
  box-shadow:0 14px 34px rgba(49,46,129,.32);display:flex;justify-content:space-between;
  align-items:center;flex-wrap:wrap;gap:1rem}
.studio-banner:after{content:"";position:absolute;right:-70px;top:-90px;width:300px;height:300px;border-radius:50%;
  background:radial-gradient(circle,rgba(6,182,212,.55),rgba(6,182,212,0) 68%)}
.studio-banner h1{margin:0 !important;font-size:1.85rem !important;color:#fff !important;position:relative;z-index:1}
.studio-banner p{margin:.35rem 0 0 !important;color:#C7D2FE !important;font-weight:500;position:relative;z-index:1}
.studio-badge{position:relative;z-index:1;background:rgba(255,255,255,.14);border:1px solid rgba(255,255,255,.35);
  color:#fff !important;padding:.5rem 1.05rem;border-radius:999px;font-size:.82rem;font-weight:700;backdrop-filter:blur(6px)}

/* tabs */
.stTabs [data-baseweb="tab-list"]{gap:.4rem;background:#fff;padding:.4rem;border-radius:14px;
  border:1px solid #C7D2FE;margin-bottom:1rem;box-shadow:0 4px 14px rgba(67,56,202,.08)}
.stTabs [data-baseweb="tab-highlight"],.stTabs [data-baseweb="tab-border"]{display:none}
.stTabs [data-baseweb="tab"]{border-radius:10px;padding:.55rem 1.1rem;background:transparent}
.stTabs [data-baseweb="tab"] p{font-weight:700 !important;color:#3730A3 !important}
.stTabs [aria-selected="true"]{background:linear-gradient(135deg,#4338CA,#2563EB) !important}
.stTabs [aria-selected="true"] p{color:#fff !important}

/* cards */
[data-testid="stVerticalBlockBorderWrapper"]{background:#fff !important;border:1px solid #C7D2FE !important;
  border-radius:16px !important;box-shadow:0 6px 18px rgba(67,56,202,.07)}
[data-testid="stMetric"]{background:#fff;border:1px solid #C7D2FE;border-left:5px solid #4338CA;border-radius:14px;
  padding:.8rem 1rem;box-shadow:0 4px 12px rgba(67,56,202,.08)}
[data-testid="stMetricLabel"] p{color:#3730A3 !important;font-weight:700 !important}
[data-testid="stMetricValue"] div{color:#0B1120 !important;font-weight:800 !important}
.stButton>button,.stDownloadButton>button{background:linear-gradient(135deg,#4338CA,#2563EB) !important;border:none !important;
  border-radius:10px !important;font-weight:700 !important;box-shadow:0 4px 12px rgba(67,56,202,.28)}
.stButton>button p,.stDownloadButton>button p{color:#fff !important}
.stButton>button:hover,.stDownloadButton>button:hover{filter:brightness(1.12)}

/* route strip */
.corridor-box{background:#fff;border:1.5px solid #A5B4FC;border-radius:14px;padding:.95rem 1.2rem;margin:.8rem 0 1.05rem;
  box-shadow:0 4px 12px rgba(67,56,202,.07);line-height:2.3}
.node-pill{display:inline-block;padding:.28rem .8rem;border-radius:8px;background:#E0E7FF;color:#3730A3 !important;
  font-weight:700;font-size:.88rem}
.node-pill.origin{background:#059669;color:#fff !important}
.node-pill.hub{background:#0891B2;color:#fff !important}
.node-pill.dest{background:#E11D48;color:#fff !important}
.node-sep{color:#4338CA;font-weight:800;margin:0 .4rem}
.member-card{background:#fff;border:1px solid #C7D2FE;border-top:5px solid #4338CA;border-radius:16px;padding:1.3rem;
  box-shadow:0 6px 18px rgba(67,56,202,.08)}
.explain{background:#fff;border:1px solid #C7D2FE;border-left:5px solid #06B6D4;border-radius:12px;padding:.75rem 1rem;
  margin:0 0 1rem;color:#1E293B;font-size:.95rem}
.explain b{color:#3730A3}
.summary{background:linear-gradient(120deg,#EEF2FF,#E0F2FE);border:1px solid #A5B4FC;border-radius:14px;
  padding:1rem 1.25rem;margin:.6rem 0;font-size:1.02rem;color:#0F172A}
.summary b{color:#3730A3}
.meaning{background:#F5F3FF;border:1px solid #DDD6FE;border-radius:12px;padding:.7rem .95rem;margin-top:.8rem;
  color:#312E81;font-size:.92rem}
.legend{display:flex;flex-wrap:wrap;gap:1rem;margin:.35rem 0 .3rem;font-size:.82rem;color:#334155}
.legend i{display:inline-block;width:.85rem;height:.85rem;border-radius:50%;margin-right:.35rem;vertical-align:-2px}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)

# ----------------------------------------------------------------------
# DATA (edit the group members here)
# ----------------------------------------------------------------------
GROUP_INFO = {
    "title": "Java Logistics & Spatial Intelligence Studio",
    "course": "Linear Algebra — Industrial Engineering (Class 1)",
    "university": "President University",
    "members": [
        {"sid": "004202500061", "name": "Galang Raya Nugroho", "role": "System Architecture & Graph Matrix"},
        {"sid": "0042025000XX", "name": "Member 2 Full Name", "role": "Vector Simulation & 3D Visualization"},
        {"sid": "0042025000XX", "name": "Member 3 Full Name", "role": "Affine Image Matrix & Deployment"},
    ],
}
HUB = "Bekasi (Cikarang Hub)"
CITIES = {
    "Jakarta": (-6.2088, 106.8456), "Tangerang": (-6.1783, 106.6319), HUB: (-6.2383, 106.9756),
    "Depok": (-6.4025, 106.7942), "Bogor": (-6.5971, 106.8060), "Bandung": (-6.9175, 107.6191),
    "Cirebon": (-6.7320, 108.5523), "Purwokerto": (-7.4214, 109.2343), "Semarang": (-6.9667, 110.4167),
    "Yogyakarta": (-7.7956, 110.3695), "Surakarta (Solo)": (-7.5755, 110.8243), "Madiun": (-7.6298, 111.5239),
    "Kediri": (-7.8480, 112.0178), "Malang": (-7.9666, 112.6326), "Surabaya": (-7.2575, 112.7521),
    "Banyuwangi": (-8.2192, 114.3691),
}
ROADS = [
    ("Jakarta", "Tangerang", 30), ("Jakarta", HUB, 25), ("Jakarta", "Depok", 30), ("Jakarta", "Bogor", 60),
    ("Depok", "Bogor", 25), ("Tangerang", "Depok", 40), (HUB, "Bandung", 140), ("Jakarta", "Bandung", 150),
    ("Bogor", "Bandung", 125), (HUB, "Cirebon", 205), ("Bandung", "Cirebon", 130), ("Bandung", "Purwokerto", 240),
    ("Cirebon", "Purwokerto", 160), ("Cirebon", "Semarang", 260), ("Purwokerto", "Semarang", 220),
    ("Purwokerto", "Yogyakarta", 200), ("Semarang", "Yogyakarta", 120), ("Semarang", "Surakarta (Solo)", 100),
    ("Yogyakarta", "Surakarta (Solo)", 65), ("Surakarta (Solo)", "Madiun", 105), ("Madiun", "Kediri", 85),
    ("Madiun", "Surabaya", 170), ("Kediri", "Surabaya", 120), ("Kediri", "Malang", 105), ("Malang", "Surabaya", 95),
    ("Semarang", "Surabaya", 350), ("Surabaya", "Banyuwangi", 290), ("Malang", "Banyuwangi", 310),
]
FLEET_PROFILES = {
    "Medium Box Truck (4.5 km/L)": {"km_per_liter": 4.5, "fuel_price": 13500, "toll_per_km": 1400},
    "Heavy Container Trailer (2.8 km/L)": {"km_per_liter": 2.8, "fuel_price": 13500, "toll_per_km": 2100},
    "Light Delivery Van (11.0 km/L)": {"km_per_liter": 11.0, "fuel_price": 12500, "toll_per_km": 950},
}


@st.cache_data
def build_graph_matrices():
    names = list(CITIES)
    idx = {n: i for i, n in enumerate(names)}
    W = np.zeros((len(names), len(names)))
    for a, b, d in ROADS:
        W[idx[a], idx[b]] = W[idx[b], idx[a]] = d
    return names, W, (W > 0).astype(int)


NAMES, W_MAT, A_MAT = build_graph_matrices()


def create_nx_graph():
    G = nx.Graph()
    G.add_nodes_from(NAMES)
    G.add_weighted_edges_from(ROADS)
    return G


def format_duration(hours):
    m = int(round(hours * 60))
    return f"{m // 60}h {m % 60:02d}m"


def swap_cities():
    st.session_state.origin, st.session_state.dest = st.session_state.dest, st.session_state.origin


def style_layout(fig, height):
    fig.update_layout(height=height, margin=dict(l=0, r=0, t=8, b=0), paper_bgcolor="#FFFFFF",
                      font=dict(color=INK, family="Plus Jakarta Sans, Segoe UI, sans-serif"))
    return fig


def explain(html):
    st.markdown(f'<div class="explain">{html}</div>', unsafe_allow_html=True)


def highlight_path(df, path):
    """Colour the matrix cells that the selected route uses."""
    if not path or len(path) < 2:
        return df
    cells = set()
    for a, b in zip(path[:-1], path[1:]):
        cells |= {(a, b), (b, a)}

    def paint(_):
        s = pd.DataFrame("", index=df.index, columns=df.columns)
        for r, c in cells:
            s.loc[r, c] = "background-color:#4338CA;color:#ffffff;font-weight:700"
        return s
    try:
        return df.style.apply(paint, axis=None)
    except Exception:
        return df


def compute_dijkstra_trace(G, src, dst):
    dist = {n: math.inf for n in G}
    dist[src] = 0
    seen, rows = set(), []

    def cell(n):
        return "∞" if dist[n] == math.inf else f"{dist[n]:.0f}" + (" ✓" if n in seen else "")

    while len(seen) < len(G):
        u = min((n for n in G if n not in seen), key=lambda n: dist[n])
        if dist[u] == math.inf:
            break
        seen.add(u)
        for v, data in G[u].items():
            if v not in seen and dist[u] + data["weight"] < dist[v]:
                dist[v] = dist[u] + data["weight"]
        rows.append({"Iteration": len(rows) + 1, "Settled Node": u, **{n: cell(n) for n in NAMES}})
        if u == dst:
            break
    return pd.DataFrame(rows)


@st.cache_data(show_spinner=False)
def get_osrm_road_geometry(city_path_tuple):
    """Fetch realistic curved highway geometry along Java Island via OSRM, with straight-line fallback."""
    if not city_path_tuple or len(city_path_tuple) < 2:
        return []
    coords_str = ";".join(f"{CITIES[c][1]},{CITIES[c][0]}" for c in city_path_tuple)
    url = f"https://router.project-osrm.org/route/v1/driving/{coords_str}?overview=full&geometries=geojson"
    try:
        resp = requests.get(url, timeout=4)
        if resp.status_code == 200:
            data = resp.json()
            if data.get("routes"):
                pts = data["routes"][0]["geometry"]["coordinates"]
                return [(lat, lon) for lon, lat in pts]
    except Exception:
        pass
    return [CITIES[c] for c in city_path_tuple]


def render_folium_map(path=None, origin=None, dest=None, hub=None):
    """Render interactive OpenStreetMap with Leaflet pins (green play, red stop, gray/blue nodes) and road polyline."""
    m = folium.Map(
        location=[-7.15, 110.2],
        zoom_start=7,
        tiles="OpenStreetMap",
        control_scale=True,
    )

    # Subtle background highway network
    for a, b, d in ROADS:
        folium.PolyLine(
            locations=[CITIES[a], CITIES[b]],
            color=SLATE,
            weight=2,
            opacity=0.45,
            tooltip=f"{a} ↔ {b}: {d} km",
        ).add_to(m)

    # Active optimal corridor with realistic road curve
    if path and len(path) > 1:
        road_coords = get_osrm_road_geometry(tuple(path))
        folium.PolyLine(
            locations=road_coords,
            color="#FFFFFF",
            weight=9,
            opacity=0.85,
        ).add_to(m)
        folium.PolyLine(
            locations=road_coords,
            color=INDIGO,
            weight=5.5,
            opacity=0.95,
            tooltip="Optimal Logistics Corridor",
        ).add_to(m)

        # Segment distance badges along midpoint of each leg
        for a, b in zip(path[:-1], path[1:]):
            mid_lat = (CITIES[a][0] + CITIES[b][0]) / 2
            mid_lon = (CITIES[a][1] + CITIES[b][1]) / 2
            dist_km = int(W_MAT[NAMES.index(a), NAMES.index(b)])
            folium.Marker(
                location=[mid_lat, mid_lon],
                icon=folium.DivIcon(
                    html=f'<div style="background:#FFFFFF;border:1.5px solid #4338CA;color:#312E81;'
                         f'font-weight:800;font-size:10.5px;padding:1px 5px;border-radius:6px;'
                         f'white-space:nowrap;box-shadow:0 2px 5px rgba(0,0,0,0.18);">{dist_km} km</div>'
                ),
            ).add_to(m)

    # City pins (Green Play = Origin, Red Stop = Destination, Blue Truck = Hub, Dark Gray = Other cities)
    stops = {}
    if path:
        for i, c in enumerate(path):
            stops.setdefault(c, []).append(str(i + 1))

    for city, (lat, lon) in CITIES.items():
        stop_label = f" (Stop #{'/'.join(stops[city])})" if city in stops else ""
        if city == origin:
            icon = folium.Icon(color="green", icon="play", prefix="fa")
            popup_html = f"<b>ORIGIN: {city}</b>{stop_label}"
        elif city == dest:
            icon = folium.Icon(color="red", icon="stop", prefix="fa")
            popup_html = f"<b>DESTINATION: {city}</b>{stop_label}"
        elif hub and city == hub:
            icon = folium.Icon(color="cadetblue", icon="truck", prefix="fa")
            popup_html = f"<b>TRANSIT HUB: {city}</b>{stop_label}"
        elif path and city in path:
            icon = folium.Icon(color="blue", icon="map-marker", prefix="fa")
            popup_html = f"<b>Waypoint: {city}</b>{stop_label}"
        else:
            icon = folium.Icon(color="gray", icon="circle", prefix="fa")
            popup_html = f"<b>{city}</b>"

        folium.Marker(
            location=[lat, lon],
            popup=folium.Popup(popup_html, max_width=230),
            tooltip=f"{city}{stop_label}",
            icon=icon,
        ).add_to(m)

    return m


# ----------------------------------------------------------------------
# BANNER + TABS
# ----------------------------------------------------------------------
st.markdown(f"""
<div class="studio-banner"><div>
<h1>🧭 {GROUP_INFO['title']}</h1><p>{GROUP_INFO['course']} • {GROUP_INFO['university']}</p></div>
<div class="studio-badge">Linear Algebra • Graph Theory • Spatial Matrices</div></div>
""", unsafe_allow_html=True)

tab_route, tab_vec, tab_mat, tab_team = st.tabs([
    "🚛 Shortest Path (Java Island)", "📐 Vector Operations & Visualization",
    "🖼️ Geometric Transformations", "👥 Project Overview"])

# ======================================================================
# TAB 1: SHORTEST PATH
# ======================================================================
with tab_route:
    G = create_nx_graph()
    path = None
    explain("<b>Goal:</b> find the shortest road route between two cities on Java. Pick an origin and a destination "
            "(add a transit hub if the truck must stop somewhere), then read the route, the cost estimate and the "
            "matrices below.")
    st.session_state.setdefault("origin", HUB)
    st.session_state.setdefault("dest", "Surabaya")

    st.markdown("#### 1 · Choose the route")
    with st.container(border=True):
        c1, c2, c3, c4 = st.columns([2.4, 0.9, 2.4, 2.4])
        origin = c1.selectbox("🟢 Origin City", NAMES, key="origin", help="Where the trip starts.")
        c2.markdown("<div style='height:1.75rem'></div>", unsafe_allow_html=True)
        c2.button("⇄ Swap", on_click=swap_cities, use_container_width=True)
        dest = c3.selectbox("🔴 Destination City", NAMES, key="dest", help="Where the trip ends.")
        hub_opt = c4.selectbox("🔵 Mandatory Transit Hub (optional)", ["None (direct optimal)"] + NAMES,
                               help="Force the route to pass through this city, for example a warehouse.")
        s1, s2, s3 = st.columns([2.4, 2.4, 3])
        fleet_name = s1.selectbox("🚚 Fleet Vehicle", list(FLEET_PROFILES))
        avg_speed = s2.slider("Cruising speed (km/h)", 40, 95, 60, 5)
        route_choice = s3.radio("Route preference", ["#1 Shortest (Dijkstra)", "#2 Alternative (2nd best)"],
                                horizontal=True)
    hub = None if hub_opt.startswith("None") else hub_opt

    if origin == dest:
        st.warning("Origin and destination are the same city. Please choose two different cities.")
    elif hub in (origin, dest):
        st.warning("The transit hub must differ from the origin and destination (or set it to None).")
    else:
        direct = nx.shortest_path(G, origin, dest, weight="weight")
        best_len = nx.path_weight(G, direct, weight="weight")
        if hub is None:
            cands = list(islice(nx.shortest_simple_paths(G, origin, dest, weight="weight"), 2))
            path = cands[0] if route_choice.startswith("#1") or len(cands) == 1 else cands[1]
        else:
            path = nx.shortest_path(G, origin, hub, weight="weight") + nx.shortest_path(G, hub, dest, weight="weight")[1:]
            if route_choice.startswith("#2"):
                st.info("A transit hub is set, so the route is the shortest path through that hub.")
        total_km = nx.path_weight(G, path, weight="weight")
        fleet = FLEET_PROFILES[fleet_name]
        liters = total_km / fleet["km_per_liter"]
        cost = liters * fleet["fuel_price"] + total_km * fleet["toll_per_km"]

        st.markdown("#### 2 · Read the result")
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Total distance", f"{total_km:,.0f} km",
                  delta=None if total_km == best_len else f"+{total_km - best_len:.0f} km vs shortest",
                  delta_color="inverse")
        m2.metric("Transit time", format_duration(total_km / avg_speed), f"{len(path)} cities", delta_color="off")
        m3.metric("Fuel needed", f"{liters:,.1f} L", f"{fleet['km_per_liter']} km/L", delta_color="off")
        m4.metric("Fuel + toll estimate", f"Rp {cost:,.0f}")
        st.caption("Cost is a rough estimate from the fuel price, efficiency and toll rate set in FLEET_PROFILES.")
        via = f" via {', '.join(path[1:-1])}" if len(path) > 2 else " on a direct road"
        st.markdown(f'<div class="summary">The selected route from <b>{origin}</b> to <b>{dest}</b> is '
                    f'<b>{total_km:,.0f} km</b>{via}, about <b>{format_duration(total_km / avg_speed)}</b> at '
                    f'{avg_speed} km/h.</div>', unsafe_allow_html=True)

        pills = [f'<span class="node-pill {"origin" if i == 0 else "dest" if i == len(path) - 1 else "hub" if c == hub else ""}">{c}</span>'
                 for i, c in enumerate(path)]
        st.markdown('<div class="corridor-box"><b>Route:</b>&nbsp; ' + '<span class="node-sep">→</span>'.join(pills)
                    + "</div>", unsafe_allow_html=True)

        col_map, col_tbl = st.columns([1.5, 1], gap="medium")
        with col_map:
            with st.container(border=True):
                st.subheader("🗺️ Java Island OpenStreetMap Network")
                f_map = render_folium_map(path, origin, dest, hub)
                st_folium(f_map, height=490, use_container_width=True, returned_objects=[])
                st.markdown('<div class="legend"><span><i style="background:#10B981"></i>Origin (Play)</span>'
                            '<span><i style="background:#E11D48"></i>Destination (Stop)</span>'
                            '<span><i style="background:#06B6D4"></i>Transit hub</span>'
                            '<span><i style="background:#2563EB"></i>Waypoint on route</span>'
                            '<span><i style="background:#64748B"></i>Other city</span></div>', unsafe_allow_html=True)
                st.caption("Zoom/pan the OpenStreetMap canvas and click or hover any pin to inspect city & stop order.")
        with col_tbl:
            with st.container(border=True):
                st.subheader("📋 Segment Breakdown")
                rows, cum = [], 0
                for a, b in zip(path[:-1], path[1:]):
                    cum += G[a][b]["weight"]
                    rows.append({"Leg": len(rows) + 1, "From": a, "To": b,
                                 "Distance (km)": int(G[a][b]["weight"]), "Cumulative (km)": int(cum)})
                df_seg = pd.DataFrame(rows)
                st.dataframe(df_seg, use_container_width=True, hide_index=True)
                st.download_button("⬇️ Download breakdown (CSV)", df_seg.to_csv(index=False),
                                   "route_breakdown.csv", "text/csv")
                st.info("**Matrix path sum (entries of W):**  `" + " + ".join(str(r["Distance (km)"]) for r in rows)
                        + f" = {int(total_km)} km`")
                with st.expander("🔍 Dijkstra step by step"):
                    st.caption("Best-known distance (km) to every city after each step; ✓ = final.")
                    st.dataframe(compute_dijkstra_trace(G, origin, hub or dest), use_container_width=True,
                                 hide_index=True)

    st.divider()
    st.markdown("#### 3 · The matrices behind the graph")
    st.markdown(r"""
For $n=16$ cities, the **adjacency matrix** $A\in\{0,1\}^{16\times16}$ has $A_{ij}=1$ when a direct road links
cities $i$ and $j$. The **weighted matrix** $W$ stores the road length, $W_{ij}=d_{ij}$ (0 = no direct road). The entry
$(A^k)_{ij}$ counts the **walks of length $k$** from $i$ to $j$. Cells used by the selected route are highlighted.
""")
    t1, t2, t3, t4 = st.tabs(["Adjacency A", "Weighted W + heatmap", "Walks A^k", "All-pairs distance D"])
    with t1:
        st.dataframe(highlight_path(pd.DataFrame(A_MAT, index=NAMES, columns=NAMES), path), use_container_width=True)
        st.caption(f"Size {A_MAT.shape[0]}×{A_MAT.shape[1]} | symmetric: {bool(np.array_equal(A_MAT, A_MAT.T))} | "
                   f"roads: {int(A_MAT.sum() // 2)}")
    with t2:
        df_w = pd.DataFrame(W_MAT.astype(int), index=NAMES, columns=NAMES)
        st.dataframe(highlight_path(df_w, path), use_container_width=True)
        st.download_button("⬇️ Download W (CSV)", df_w.to_csv(), "weighted_matrix.csv", "text/csv")
        hm = go.Figure(go.Heatmap(z=W_MAT, x=NAMES, y=NAMES, colorbar=dict(title="km"),
                                  colorscale=[[0, "#EEF2FF"], [0.35, "#A5B4FC"], [0.7, "#4338CA"], [1, "#1E1B4B"]]))
        style_layout(hm, 480).update_layout(yaxis=dict(autorange="reversed"))
        st.plotly_chart(hm, use_container_width=True)
    with t3:
        k_pow = st.slider("Walk length k", 1, 6, 2)
        Ak = np.linalg.matrix_power(A_MAT, k_pow)
        st.dataframe(pd.DataFrame(Ak, index=NAMES, columns=NAMES), use_container_width=True)
        if origin != dest:
            st.success(f"There are **{int(Ak[NAMES.index(origin), NAMES.index(dest)])}** walks of length {k_pow} "
                       f"from **{origin}** to **{dest}**.")
    with t4:
        D_all = nx.floyd_warshall_numpy(G, nodelist=NAMES, weight="weight")
        st.dataframe(pd.DataFrame(D_all.astype(int), index=NAMES, columns=NAMES), use_container_width=True)
        st.caption("Floyd–Warshall: D[i, j] is the shortest road distance in km.")


# ======================================================================
# TAB 2: VECTORS
# ----------------------------------------------------------------------
def fmt_v(v):
    return "(" + ", ".join(f"{x:.4g}" for x in v) + ")"


def plot_vector_space(vecs, dim, mesh_pair=None):
    bound = max(1.0, float(np.abs(np.array([v for v, _ in vecs.values()], dtype=float)).max())) * 1.25
    fig = go.Figure()
    if dim == 2:
        for label, (v, col) in vecs.items():
            fig.add_trace(go.Scatter(x=[0, v[0]], y=[0, v[1]], mode="lines", name=f"{label} = {fmt_v(v)}",
                                     line=dict(color=col, width=3.5)))
            fig.add_annotation(x=v[0], y=v[1], ax=0, ay=0, xref="x", yref="y", axref="x", ayref="y",
                               showarrow=True, arrowhead=3, arrowwidth=3, arrowcolor=col)
        fig.update_xaxes(range=[-bound, bound], zeroline=True, gridcolor="#E0E7FF")
        fig.update_yaxes(range=[-bound, bound], zeroline=True, scaleanchor="x", scaleratio=1, gridcolor="#E0E7FF")
        style_layout(fig, 490).update_layout(plot_bgcolor="#F8FAFF")
    else:
        for label, (v, col) in vecs.items():
            fig.add_trace(go.Scatter3d(x=[0, v[0]], y=[0, v[1]], z=[0, v[2]], mode="lines",
                                       name=f"{label} = {fmt_v(v)}", line=dict(color=col, width=7)))
            if np.linalg.norm(v) > 1e-12:
                fig.add_trace(go.Cone(x=[v[0]], y=[v[1]], z=[v[2]], u=[v[0]], v=[v[1]], w=[v[2]], anchor="tip",
                                      sizemode="absolute", sizeref=bound * 0.12, showscale=False,
                                      colorscale=[[0, col], [1, col]], hoverinfo="skip", showlegend=False))
        if mesh_pair is not None:
            a, b = mesh_pair
            p = np.array([[0, 0, 0], a, a + b, b])
            fig.add_trace(go.Mesh3d(x=p[:, 0], y=p[:, 1], z=p[:, 2], i=[0, 0], j=[1, 2], k=[2, 3],
                                    color=SAPPHIRE, opacity=0.25, name="Spanned parallelogram", showlegend=True))
        style_layout(fig, 560).update_layout(scene=dict(
            xaxis=dict(range=[-bound, bound], title="X"), yaxis=dict(range=[-bound, bound], title="Y"),
            zaxis=dict(range=[-bound, bound], title="Z"), aspectmode="cube"))
    fig.update_layout(legend=dict(orientation="h", y=-0.06))
    return fig


OP_MEANING = {
    "Vector Addition": "Place v at the tip of u. The sum is the arrow from the start of u to the end of v: the combined effect of both.",
    "Vector Subtraction": "u − v is the arrow from the tip of v to the tip of u: the difference between the two vectors.",
    "Scalar Multiplication": "Multiplying by k stretches the arrow by |k|. A negative k also flips its direction.",
    "Dot Product": "One number that shows how much two vectors point the same way: positive means similar direction, zero means perpendicular, negative means opposite.",
    "Cross Product": "A new vector perpendicular to both u and v. Its length equals the area of the parallelogram they span.",
    "Vector Magnitude": "The length of the arrow, found with the Pythagorean theorem.",
    "Angle Between Vectors": "The angle between the two arrows, found from the dot product.",
    "Vector Projection": "The shadow of u on the line of v. What is left over is perpendicular to v.",
}
PRESETS = ["Custom input", "Crane hoist resultant (addition)", "Force along an inclined ramp (projection)",
           "Torque from a moment arm (cross product, 3D)"]

with tab_vec:
    explain("<b>Goal:</b> see what each vector operation means. Pick two vectors (or a preset), choose an operation, "
            "and compare the calculation with the picture.")
    with st.container(border=True):
        v_c1, v_c2 = st.columns([1.2, 2.8])
        preset = v_c2.selectbox("Engineering scenario preset", PRESETS)
        pid = PRESETS.index(preset)
        dim = v_c1.radio("Coordinate space", [2, 3], index=1 if pid == 3 else 0, horizontal=True,
                         format_func=lambda d: f"{d}D", key=f"dim_{pid}")
        def_a, def_b, def_op = [3.0, 2.0, 1.0], [1.0, 4.0, 2.0], "Vector Addition"
        if pid == 1:
            def_a, def_b, def_op = [4.0, 3.0, 0.0], [-2.0, 5.0, 0.0], "Vector Addition"
        elif pid == 2:
            def_a, def_b, def_op = [2.0, -5.0, 0.0], [4.0, 2.0, 0.0], "Vector Projection"
        elif pid == 3:
            def_a, def_b, def_op = [2.0, 0.0, 1.0], [0.0, 3.0, 2.0], "Cross Product"
        axes = "xyz"[:dim]
        col_a, col_b = st.columns(2)
        with col_a:
            st.markdown("**Vector u**")
            ca = st.columns(dim)
            u = np.array([ca[i].number_input(f"u_{axes[i]}", value=def_a[i], step=0.5, key=f"u_{pid}_{dim}_{i}")
                          for i in range(dim)])
        with col_b:
            st.markdown("**Vector v**")
            cb = st.columns(dim)
            v = np.array([cb[i].number_input(f"v_{axes[i]}", value=def_b[i], step=0.5, key=f"v_{pid}_{dim}_{i}")
                          for i in range(dim)])
        ops = ["Vector Addition", "Vector Subtraction", "Scalar Multiplication", "Dot Product", "Cross Product",
               "Vector Magnitude", "Angle Between Vectors", "Vector Projection"]
        op = st.selectbox("Operation", ops, index=ops.index(def_op), key=f"op_{pid}")

    vecs_plot = {"u": (u, INDIGO), "v": (v, CYAN)}
    mesh_pair = None
    left_v, right_v = st.columns([1.15, 1.5])
    with left_v:
        with st.container(border=True):
            st.subheader("Step-by-step solution")
            if op == "Vector Addition":
                r = u + v
                st.latex(r"\vec{u}+\vec{v}=(u_1+v_1,\ u_2+v_2,\dots)")
                st.write(f"{fmt_v(u)} + {fmt_v(v)} = **{fmt_v(r)}**")
                vecs_plot["u + v"] = (r, ROSE)
            elif op == "Vector Subtraction":
                r = u - v
                st.latex(r"\vec{u}-\vec{v}=(u_1-v_1,\ u_2-v_2,\dots)")
                st.write(f"{fmt_v(u)} − {fmt_v(v)} = **{fmt_v(r)}**")
                vecs_plot["u − v"] = (r, ROSE)
            elif op == "Scalar Multiplication":
                k_sc = st.number_input("Scalar k", value=2.0, step=0.5)
                st.latex(r"k\vec{u}=(ku_1,\ ku_2,\dots)")
                st.write(f"k·u = **{fmt_v(k_sc * u)}**  |  k·v = **{fmt_v(k_sc * v)}**")
                vecs_plot["k·u"] = (k_sc * u, ROSE)
                vecs_plot["k·v"] = (k_sc * v, VIOLET)
            elif op == "Dot Product":
                dp = float(np.dot(u, v))
                st.latex(r"\vec{u}\cdot\vec{v}=\sum_{i} u_i v_i")
                st.write("u · v = " + " + ".join(f"({u[i]:g})({v[i]:g})" for i in range(dim)) + f" = **{dp:.6g}**")
                if abs(dp) < 1e-12:
                    st.success("The dot product is 0, so the vectors are orthogonal.")
            elif op == "Cross Product":
                if dim == 2:
                    z = float(u[0] * v[1] - u[1] * v[0])
                    st.latex(r"(\vec{u}\times\vec{v})_z=u_1v_2-u_2v_1")
                    st.write(f"Signed parallelogram area (z-component): **{z:.6g}**")
                    st.info("Switch the coordinate space to 3D to see the full cross-product vector.")
                else:
                    cp = np.cross(u, v)
                    st.latex(r"\vec{u}\times\vec{v}=\begin{vmatrix}\mathbf{i}&\mathbf{j}&\mathbf{k}\\u_1&u_2&u_3\\v_1&v_2&v_3\end{vmatrix}")
                    st.write(f"u × v = **{fmt_v(cp)}**  |  area = ‖u × v‖ = **{np.linalg.norm(cp):.6g}**")
                    vecs_plot["u × v"] = (cp, ROSE)
                    mesh_pair = (u, v)
            elif op == "Vector Magnitude":
                st.latex(r"\|\vec{u}\|=\sqrt{u_1^2+u_2^2+\dots}")
                st.write(f"‖u‖ = **{np.linalg.norm(u):.6g}**  |  ‖v‖ = **{np.linalg.norm(v):.6g}**")
            elif op == "Angle Between Vectors":
                nu, nv = np.linalg.norm(u), np.linalg.norm(v)
                st.latex(r"\theta=\arccos\left(\frac{\vec{u}\cdot\vec{v}}{\|\vec{u}\|\|\vec{v}\|}\right)")
                if nu < 1e-12 or nv < 1e-12:
                    st.error("The angle is undefined for a zero vector.")
                else:
                    rad = math.acos(float(np.clip(np.dot(u, v) / (nu * nv), -1, 1)))
                    st.write(f"θ = **{math.degrees(rad):.4f}°** ({rad:.4f} rad)")
            else:
                st.latex(r"\operatorname{proj}_{\vec{v}}\vec{u}=\frac{\vec{u}\cdot\vec{v}}{\vec{v}\cdot\vec{v}}\,\vec{v}")
                vv = float(np.dot(v, v))
                if vv < 1e-12:
                    st.error("Cannot project onto a zero vector.")
                else:
                    pr = (float(np.dot(u, v)) / vv) * v
                    st.write(f"proj_v u = **{fmt_v(pr)}**  |  orthogonal part = {fmt_v(u - pr)}")
                    vecs_plot["proj_v u"] = (pr, ROSE)
            st.markdown(f'<div class="meaning"><b>What it means:</b> {OP_MEANING[op]}</div>', unsafe_allow_html=True)
    with right_v:
        with st.container(border=True):
            st.subheader("Vector space")
            st.plotly_chart(plot_vector_space(vecs_plot, dim, mesh_pair), use_container_width=True)


# ======================================================================
# TAB 3: TRANSFORMATIONS
# ----------------------------------------------------------------------
@st.cache_data
def sample_grid_image():
    w, h = 480, 320
    img = Image.new("RGB", (w, h), (238, 242, 255))
    d = ImageDraw.Draw(img)
    for gx in range(0, w, 40):
        d.line([(gx, 0), (gx, h)], fill=(199, 210, 254), width=1)
    for gy in range(0, h, 40):
        d.line([(0, gy), (w, gy)], fill=(199, 210, 254), width=1)
    d.line([(w // 2, 0), (w // 2, h)], fill=(148, 163, 184), width=2)
    d.line([(0, h // 2), (w, h // 2)], fill=(148, 163, 184), width=2)
    d.rectangle([65, 65, 95, 250], fill=(49, 46, 129))
    d.rectangle([65, 65, 185, 95], fill=(49, 46, 129))
    d.rectangle([65, 140, 155, 168], fill=(49, 46, 129))
    d.ellipse([300, 45, 420, 165], fill=(37, 99, 235), outline=(15, 23, 42), width=3)
    d.polygon([(310, 280), (430, 280), (370, 185)], fill=(6, 182, 212), outline=(15, 23, 42))
    d.rectangle([2, 2, w - 3, h - 3], outline=(15, 23, 42), width=3)
    return img


def mat_translate(tx, ty):
    return np.array([[1, 0, tx], [0, 1, ty], [0, 0, 1]], dtype=float)


def transform_image_affine(img, M):
    """M works on centred coordinates with the y-axis pointing up."""
    w, h = img.size
    F = np.diag([1.0, -1.0, 1.0])
    M_img = F @ M @ F
    corners = np.array([[-w / 2, -h / 2, 1], [w / 2, -h / 2, 1], [w / 2, h / 2, 1], [-w / 2, h / 2, 1]]).T
    tc = M_img @ corners
    mn, mx = np.floor(tc[:2].min(axis=1)), np.ceil(tc[:2].max(axis=1))
    out_w, out_h = int(min(max(mx[0] - mn[0], 1), 2000)), int(min(max(mx[1] - mn[1], 1), 2000))
    P = mat_translate(w / 2, h / 2) @ np.linalg.inv(M_img) @ mat_translate(mn[0], mn[1])
    return img.transform((out_w, out_h), Image.Transform.AFFINE,
                         (P[0, 0], P[0, 1], P[0, 2], P[1, 0], P[1, 1], P[1, 2]),
                         resample=Image.Resampling.BICUBIC, fillcolor=(248, 250, 252))


def to_bmatrix(M):
    return r"\begin{bmatrix}" + r"\\".join(" & ".join(f"{x:.4g}" for x in row) for row in M) + r"\end{bmatrix}"


TPRESETS = {
    "Rotate the image (start here)": dict(on=["Rotation"], ang=25),
    "Turn upside down (rotate 180°)": dict(on=["Rotation"], ang=180),
    "Mirror image (reflect across y-axis)": dict(on=["Reflection"], ref="y-axis"),
    "Italic slant (shear)": dict(on=["Shearing"], shx=0.5),
    "Zoom and move (scale + translate)": dict(on=["Scaling", "Translation"], sx=1.5, sy=1.5, tx=60, ty=40),
    "Rotate, then mirror (combination)": dict(on=["Rotation", "Reflection"], ang=45, ref="x-axis"),
}

with tab_mat:
    explain("<b>Goal:</b> see how a matrix moves an image. Tick the transformations you want, adjust the sliders, "
            "and watch the 3×3 matrix and the picture change together.")
    with st.container(border=True):
        up_img = st.file_uploader("Upload an image (PNG/JPG) or use the built-in calibration grid",
                                  type=["png", "jpg", "jpeg"])
        base_img = None
        if up_img is not None:
            try:
                base_img = Image.open(up_img).convert("RGB")
                base_img.thumbnail((500, 500))
            except Exception:
                st.error("That file could not be read as an image. Using the default grid instead.")
        if base_img is None:
            base_img = sample_grid_image()
        w, h = base_img.size

        mode_t = st.radio("Mode", ["Standard controls (combine any transformations)", "Custom 3×3 matrix input"],
                          horizontal=True)
        if mode_t.startswith("Standard"):
            tp = st.selectbox("Quick start", list(TPRESETS), help="Pick an example, then fine-tune it with the sliders.")
            P, q = TPRESETS[tp], list(TPRESETS).index(tp)
            names = ["Reflection", "Scaling", "Rotation", "Shearing", "Translation"]
            chk = st.columns(5)
            on = {n: chk[i].checkbox(n, value=(n in P["on"]), key=f"on_{n}_{q}") for i, n in enumerate(names)}
            mats, said = {n: np.eye(3) for n in names}, []
            pc = st.columns(5)
            if on["Reflection"]:
                with pc[0]:
                    refs = ["x-axis", "y-axis", "Origin", "y = x", "y = -x"]
                    ref = st.selectbox("Reflect across", refs, index=refs.index(P.get("ref", "y-axis")), key=f"ref_{q}")
                    mats["Reflection"] = np.array({
                        "x-axis": [[1, 0, 0], [0, -1, 0], [0, 0, 1]], "y-axis": [[-1, 0, 0], [0, 1, 0], [0, 0, 1]],
                        "Origin": [[-1, 0, 0], [0, -1, 0], [0, 0, 1]], "y = x": [[0, 1, 0], [1, 0, 0], [0, 0, 1]],
                        "y = -x": [[0, -1, 0], [-1, 0, 0], [0, 0, 1]]}[ref], dtype=float)
                    said.append(f"mirrored across the {ref}")
            if on["Scaling"]:
                with pc[1]:
                    sx = st.slider("Scale X", 0.2, 3.0, P.get("sx", 1.4), 0.1, key=f"sx_{q}")
                    sy = st.slider("Scale Y", 0.2, 3.0, P.get("sy", 0.8), 0.1, key=f"sy_{q}")
                    mats["Scaling"] = np.diag([sx, sy, 1.0])
                    said.append(f"scaled to {sx:g}× wide and {sy:g}× tall")
            if on["Rotation"]:
                with pc[2]:
                    ang = st.slider("Angle θ (° counter-clockwise)", -180, 180, P.get("ang", 25), key=f"ang_{q}")
                    th = math.radians(ang)
                    mats["Rotation"] = np.array([[math.cos(th), -math.sin(th), 0], [math.sin(th), math.cos(th), 0],
                                                 [0, 0, 1]])
                    said.append(f"rotated {ang}° counter-clockwise")
            if on["Shearing"]:
                with pc[3]:
                    shx = st.slider("Shear X", -1.0, 1.0, P.get("shx", 0.35), 0.05, key=f"shx_{q}")
                    shy = st.slider("Shear Y", -1.0, 1.0, P.get("shy", 0.0), 0.05, key=f"shy_{q}")
                    mats["Shearing"] = np.array([[1, shx, 0], [shy, 1, 0], [0, 0, 1]])
                    said.append(f"slanted (shear x={shx:g}, y={shy:g})")
            if on["Translation"]:
                with pc[4]:
                    tx = st.slider("Shift X (px, right +)", -200, 200, P.get("tx", 50), key=f"tx_{q}")
                    ty = st.slider("Shift Y (px, up +)", -200, 200, P.get("ty", 30), key=f"ty_{q}")
                    mats["Translation"] = mat_translate(tx, ty)
                    said.append(f"moved {tx} px right and {ty} px up")
            M = mats["Translation"] @ mats["Shearing"] @ mats["Rotation"] @ mats["Scaling"] @ mats["Reflection"]
            if said:
                st.markdown('<div class="meaning"><b>In plain words:</b> the image is ' + ", then ".join(said)
                            + ".</div>", unsafe_allow_html=True)
            else:
                st.info("No transformation selected, so M is the identity matrix and the image stays the same.")
        else:
            st.caption("Edit the top two rows of M. The bottom row stays [0, 0, 1].")
            mc = st.columns(3)
            M = np.array([[mc[0].number_input("M[1,1]", value=1.0, step=0.1),
                           mc[1].number_input("M[1,2]", value=0.3, step=0.1),
                           mc[2].number_input("M[1,3] (tx)", value=0.0, step=10.0)],
                          [mc[0].number_input("M[2,1]", value=0.0, step=0.1),
                           mc[1].number_input("M[2,2]", value=1.0, step=0.1),
                           mc[2].number_input("M[2,3] (ty)", value=0.0, step=10.0)],
                          [0.0, 0.0, 1.0]], dtype=float)

    det = float(np.linalg.det(M[:2, :2]))
    cm1, cm2 = st.columns([1.1, 1.5])
    with cm1:
        with st.container(border=True):
            st.subheader("Transformation matrix M")
            st.latex("M=" + to_bmatrix(M))
            st.latex(r"\begin{bmatrix}x'\\y'\\1\end{bmatrix}=M\begin{bmatrix}x\\y\\1\end{bmatrix}")
            st.metric("det of the 2×2 part", f"{det:.4g}", "area scale factor", delta_color="off")
            st.caption("Order of the product: M = T·H·R·S·F (reflection first, translation last).")
    with cm2:
        with st.container(border=True):
            st.subheader("Geometry preview")
            box = np.array([[-w / 2, -h / 2, 1], [w / 2, -h / 2, 1], [w / 2, h / 2, 1], [-w / 2, h / 2, 1],
                            [-w / 2, -h / 2, 1]]).T
            tb = M @ box
            gf = go.Figure()
            gf.add_trace(go.Scatter(x=box[0], y=box[1], mode="lines", name="Original",
                                    line=dict(color=INDIGO, width=3), fill="toself", fillcolor="rgba(67,56,202,.12)"))
            gf.add_trace(go.Scatter(x=tb[0], y=tb[1], mode="lines", name="Transformed",
                                    line=dict(color=ROSE, width=3), fill="toself", fillcolor="rgba(225,29,72,.12)"))
            gf.update_xaxes(zeroline=True, gridcolor="#E0E7FF")
            gf.update_yaxes(zeroline=True, gridcolor="#E0E7FF", scaleanchor="x", scaleratio=1)
            style_layout(gf, 300).update_layout(plot_bgcolor="#F8FAFF", legend=dict(orientation="h", y=-0.15))
            st.plotly_chart(gf, use_container_width=True)

    if abs(det) < 1e-6:
        st.error("The matrix is singular (determinant ≈ 0), so the image cannot be transformed. Adjust the values.")
    else:
        res_img = transform_image_affine(base_img, M)
        i1, i2 = st.columns(2)
        with i1:
            with st.container(border=True):
                st.subheader("Original image")
                st.image(base_img, caption=f"{w} × {h} px", use_container_width=True)
        with i2:
            with st.container(border=True):
                st.subheader("Transformed image")
                st.image(res_img, caption=f"{res_img.size[0]} × {res_img.size[1]} px", use_container_width=True)
                buf = io.BytesIO()
                res_img.save(buf, format="PNG")
                st.download_button("⬇️ Download transformed image (PNG)", buf.getvalue(),
                                   "matrix_transformed.png", "image/png")


# ======================================================================
# TAB 4: PROJECT OVERVIEW
# ----------------------------------------------------------------------
with tab_team:
    st.subheader("👥 Group members")
    cols = st.columns(len(GROUP_INFO["members"]))
    for col, mem in zip(cols, GROUP_INFO["members"]):
        col.markdown(f"""<div class="member-card"><div style="font-size:2rem;">🎓</div>
<h4 style="margin:.4rem 0 .15rem">{mem['name']}</h4>
<p style="margin:0;font-weight:700;color:#3730A3">SID: {mem['sid']}</p>
<p style="margin:.35rem 0 0;font-size:.85rem;color:#334155">{mem['role']}</p></div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    o1, o2 = st.columns(2)
    with o1:
        with st.container(border=True):
            st.subheader("📌 Where linear algebra appears")
            st.markdown(r"""
1. **Graph theory & matrices:** the road network is stored as an adjacency matrix $A$ and a weighted matrix $W$.
   Dijkstra reads $W$, and $A^k$ counts walks between cities.
2. **Vectors:** addition, dot product, cross product, angle and projection are shown with the formula, the numbers
   and a 2D/3D plot.
3. **Transformations:** every image change is a $3\times3$ homogeneous matrix, and combining transformations is
   matrix multiplication, $M = T\,H\,R\,S\,F$.
""")
    with o2:
        with st.container(border=True):
            st.subheader("🧭 How to use the app")
            st.markdown("""
- **Shortest Path:** pick two cities (or press Swap), add an optional transit hub, then read the route, the cost
  estimate and the highlighted matrix cells.
- **Vectors:** choose a preset or type your own vectors, then pick an operation.
- **Transformations:** tick one or more transformations, move the sliders and compare the original and transformed images.
""")
    st.caption("Built with Python, Streamlit, NumPy, NetworkX, Plotly, Folium and Pillow. Road distances are approximate "
               "main-road values.")