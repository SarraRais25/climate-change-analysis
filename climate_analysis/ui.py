"""Shared look and helpers of the Streamlit pages.

Every page calls apply_style() first, so the style, the data loading and
the layout components are written once here instead of being copied in
each page.
"""

import base64

import matplotlib.pyplot as plt
import numpy as np
import streamlit as st
from matplotlib import colormaps
from matplotlib.colors import to_hex

from climate_analysis.analysis import annual_anomaly, keep_complete_years
from climate_analysis.collection import CITIES, load_weather_data

# Display name -> CSV file, built from the single list of cities
CITY_FILES = {info["name"]: f"{key}_weather.csv" for key, info in CITIES.items()}
CITY_COLORS = {"Dubai": "#1D4E89", "Milan": "#5BA4D9", "Tunis": "#D1495B"}

# Simple line icons (24x24, drawn with the current text color)
ICONS = {
    "globe": '<circle cx="12" cy="12" r="10"/><path d="M2 12h20"/>'
             '<path d="M12 2a15 15 0 0 1 4 10 15 15 0 0 1-4 10 15 15 0 0 1-4-10 '
             '15 15 0 0 1 4-10z"/>',
    "thermometer": '<path d="M14 4v10.5a4 4 0 1 1-4 0V4a2 2 0 0 1 4 0Z"/>',
    "trend": '<polyline points="22 7 13.5 15.5 8.5 10.5 2 17"/>'
             '<polyline points="16 7 22 7 22 13"/>',
    "flame": '<path d="M8.5 14.5A2.5 2.5 0 0 0 11 12c0-1.4-.5-2-1-3-1.1-2.1-.2-4 '
             '2-6 .5 2.5 2 4.9 4 6.5 2 1.6 3 3.5 3 5.5a7 7 0 1 1-14 0c0-1.2.4-2.3 '
             '1-3a2.5 2.5 0 0 0 2.5 2.5z"/>',
    "calendar": '<rect x="3" y="4" width="18" height="18" rx="2"/>'
                '<path d="M16 2v4M8 2v4M3 10h18"/>',
    "leaf": '<path d="M11 20A7 7 0 0 1 9.8 6.1C15.5 5 17 4.5 19 2c1 2 2 4.2 2 8 '
            '0 5.5-4.8 10-10 10Z"/><path d="M2 21c0-3 1.9-5.4 5.1-6 2.4-.5 '
            '4.9-2 5.9-3"/>',
    "rain": '<path d="M4 14.9A7 7 0 1 1 15.7 8h1.8a4.5 4.5 0 0 1 2.5 8.2"/>'
            '<path d="M16 14v6M8 14v6M12 16v6"/>',
    "chart": '<path d="M12 20V10M18 20V4M6 20v-4"/>',
    "sigma": '<path d="M18 7V4H6l6 8-6 8h12v-3"/>',
    "table": '<rect x="3" y="3" width="18" height="18" rx="2"/>'
             '<path d="M3 9h18M3 15h18M9 3v18"/>',
    "shield": '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>'
              '<path d="m9 12 2 2 4-4"/>',
    "pin": '<path d="M20 10c0 6-8 12-8 12s-8-6-8-12a8 8 0 0 1 16 0Z"/>'
           '<circle cx="12" cy="10" r="3"/>',
    "info": '<circle cx="12" cy="12" r="10"/><path d="M12 16v-4M12 8h.01"/>',
}

STYLE = """
<style>
/* ---------- Page ---------- */
.block-container {
    padding-top: 3.2rem;
    padding-bottom: 2rem;
    max-width: 1240px;
}
h1, h2, h3 { letter-spacing: -0.01em; }

/* ---------- Header banner with warming stripes ---------- */
.hero {
    position: relative;
    border-radius: 14px;
    overflow: hidden;
    min-height: 240px;
    padding: 2.6rem 2.8rem 2.2rem 2.8rem;
    margin-bottom: 1.4rem;
    background-color: #0B1F33;
    background-size: cover;
    background-position: center;
    box-shadow: 0 12px 30px rgba(11, 31, 51, 0.18);
}
.hero .eyebrow {
    display: inline-block;
    text-transform: uppercase;
    letter-spacing: 0.14em;
    font-size: 0.72rem;
    font-weight: 700;
    color: #CBD5E1;
    border: 1px solid rgba(203, 213, 225, 0.4);
    border-radius: 999px;
    padding: 0.25rem 0.7rem;
    margin-bottom: 0.9rem;
}
.hero h1 {
    color: #FFFFFF;
    font-size: 2.4rem;
    font-weight: 700;
    line-height: 1.15;
    margin: 0 0 0.6rem 0;
    padding: 0;
    max-width: 640px;
}
.hero p {
    color: #E2E8F0;
    font-size: 1.05rem;
    line-height: 1.55;
    margin: 0;
    max-width: 560px;
}
.hero .credit {
    position: absolute;
    right: 1.2rem;
    bottom: 0.8rem;
    font-size: 0.72rem;
    color: rgba(255, 255, 255, 0.85);
    background: rgba(11, 31, 51, 0.55);
    padding: 0.2rem 0.55rem;
    border-radius: 6px;
}

/* ---------- Cards: metrics and bordered containers ---------- */
div[data-testid="stMetric"] {
    background: #FFFFFF;
    border: 1px solid #E2E8F0;
    padding: 18px 20px;
    border-radius: 12px;
    box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04);
}
div[data-testid="stMetricLabel"] p {
    text-transform: uppercase;
    letter-spacing: 0.06em;
    font-size: 0.74rem;
    font-weight: 700;
    color: #64748B;
}
div[data-testid="stMetricValue"] {
    color: #0B1F33;
    font-weight: 700;
}
div[class*="st-key-card-"] {
    background: #FFFFFF;
    border-radius: 12px;
    box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04);
}

/* ---------- Section titles ---------- */
.section {
    display: flex;
    align-items: flex-start;
    gap: 0.9rem;
    margin: 1.6rem 0 0.9rem 0;
}
.section .icon {
    flex: none;
    width: 40px;
    height: 40px;
    border-radius: 10px;
    background: #E8EEF6;
    color: #1D4E89;
    display: flex;
    align-items: center;
    justify-content: center;
}
.section .icon svg { width: 22px; height: 22px; }
.section .eyebrow {
    text-transform: uppercase;
    letter-spacing: 0.12em;
    font-size: 0.7rem;
    font-weight: 700;
    color: #1D4E89;
}
.section h3 {
    margin: 0.05rem 0 0.15rem 0;
    padding: 0;
    font-size: 1.35rem;
    font-weight: 700;
    color: #0B1F33;
}
.section .caption {
    color: #64748B;
    font-size: 0.95rem;
    line-height: 1.5;
}

/* ---------- Note box ---------- */
.note {
    display: flex;
    gap: 0.7rem;
    align-items: flex-start;
    background: #F1F5FB;
    border: 1px solid #DBE4F0;
    border-radius: 10px;
    padding: 0.8rem 1rem;
    color: #334155;
    font-size: 0.93rem;
    margin: 0.6rem 0 0.4rem 0;
}
.note svg { flex: none; width: 18px; height: 18px; color: #1D4E89; margin-top: 2px; }

/* ---------- Footer ---------- */
.footer {
    margin-top: 3rem;
    padding: 2rem 2.2rem 1.4rem 2.2rem;
    background: #0B1F33;
    border-radius: 14px;
    color: #CBD5E1;
    font-size: 0.88rem;
}
.footer .grid {
    display: grid;
    grid-template-columns: 2fr 1fr 1fr;
    gap: 2rem;
}
.footer h4 {
    color: #FFFFFF;
    font-size: 0.8rem;
    text-transform: uppercase;
    letter-spacing: 0.12em;
    margin: 0 0 0.6rem 0;
    padding: 0;
}
.footer p { margin: 0 0 0.35rem 0; line-height: 1.5; }
.footer .bottom {
    margin-top: 1.4rem;
    padding-top: 1rem;
    border-top: 1px solid rgba(203, 213, 225, 0.2);
    font-size: 0.78rem;
    color: #94A3B8;
}
</style>
"""


def icon(name, size=22):
    """Return the HTML of a line icon from ICONS.

    Parameters
    ----------
    name : str
        Key of the icon in ICONS, for example "flame".
    size : int, optional
        Width and height in pixels.

    Returns
    -------
    str
        An inline SVG element.
    """
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" '
        'viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
        f'stroke-linecap="round" stroke-linejoin="round">{ICONS[name]}</svg>'
    )


_card_counter = {"value": 0}


def card():
    """Return a white bordered container ("card") to group a chart or table.

    Use it as a context manager: ``with ui.card(): ...``. Each card gets a
    unique key, which the CSS uses to give it a white background.
    """
    _card_counter["value"] += 1
    return st.container(border=True, key=f"card-{_card_counter['value']}")


def apply_style():
    """Apply the shared CSS and the matplotlib style to the current page.

    The page configuration (title, icon, layout, navigation) is set once
    in app.py, so this function only takes care of the look.
    """
    _card_counter["value"] = 0
    st.markdown(STYLE, unsafe_allow_html=True)
    plt.rcParams.update({
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.edgecolor": "#CBD5E1",
        "axes.labelcolor": "#334155",
        "axes.titlecolor": "#0B1F33",
        "axes.titleweight": "bold",
        "axes.titlesize": 12,
        "axes.titlelocation": "left",
        "xtick.color": "#64748B",
        "ytick.color": "#64748B",
        "grid.color": "#E2E8F0",
        "grid.alpha": 1.0,
        "legend.frameon": False,
        "figure.facecolor": "white",
    })


def stripes_image(anomalies):
    """Draw "warming stripes" (one colored stripe per year) as an SVG image.

    Each year is colored from blue (colder than the baseline) to red
    (warmer), so the picture itself shows the warming.

    Parameters
    ----------
    anomalies : pandas.Series
        Annual temperature anomaly in °C, indexed by year.

    Returns
    -------
    str
        The image as a data URI, usable in CSS ("url(...)").
    """
    values = anomalies.dropna().to_numpy()
    limit = np.max(np.abs(values)) or 1.0
    colormap = colormaps["RdBu_r"]
    rects = "".join(
        f'<rect x="{i}" y="0" width="1.02" height="1" '
        f'fill="{to_hex(colormap(0.5 + value / (2 * limit)))}"/>'
        for i, value in enumerate(values)
    )
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" preserveAspectRatio="none" '
        f'viewBox="0 0 {len(values)} 1">{rects}</svg>'
    )
    encoded = base64.b64encode(svg.encode()).decode()
    return f"data:image/svg+xml;base64,{encoded}"


def hero(title, subtitle, eyebrow="Climate Change Analysis",
         anomalies=None, credit=None):
    """Show the header banner at the top of a page.

    Parameters
    ----------
    title : str
        Main title of the page.
    subtitle : str
        One or two sentences explaining the page.
    eyebrow : str, optional
        Small label written above the title.
    anomalies : pandas.Series, optional
        Annual anomalies used to draw warming stripes in the background.
    credit : str, optional
        Small text in the bottom-right corner explaining the background.
    """
    background = ""
    if anomalies is not None and anomalies.notna().sum() > 1:
        background = (
            "background-image: linear-gradient(90deg, rgba(11,31,51,0.94) 0%, "
            "rgba(11,31,51,0.70) 45%, rgba(11,31,51,0.0) 100%), "
            f"url('{stripes_image(anomalies)}');"
        )
    credit_html = f'<div class="credit">{credit}</div>' if credit else ""
    st.markdown(f"""
    <div class="hero" style="{background}">
        <div class="eyebrow">{eyebrow}</div>
        <h1>{title}</h1>
        <p>{subtitle}</p>
        {credit_html}
    </div>
    """, unsafe_allow_html=True)


def section(icon_name, title, caption=None, eyebrow=None):
    """Show a section title with a line icon, a small label and a caption.

    Parameters
    ----------
    icon_name : str
        Key of the icon in ICONS.
    title : str
        Title of the section.
    caption : str, optional
        Short explanation written under the title (HTML allowed).
    eyebrow : str, optional
        Small label written above the title.
    """
    eyebrow_html = f'<div class="eyebrow">{eyebrow}</div>' if eyebrow else ""
    caption_html = f'<div class="caption">{caption}</div>' if caption else ""
    st.markdown(f"""
    <div class="section">
        <div class="icon">{icon(icon_name)}</div>
        <div>{eyebrow_html}<h3>{title}</h3>{caption_html}</div>
    </div>
    """, unsafe_allow_html=True)


def note(text):
    """Show a short explanation box ("how to read this chart")."""
    st.markdown(f'<div class="note">{icon("info", 18)}<div>{text}</div></div>',
                unsafe_allow_html=True)


def footer():
    """Show the footer at the bottom of a page."""
    st.markdown("""
    <div class="footer">
        <div class="grid">
            <div>
                <h4>Climate Change Analysis</h4>
                <p>An analysis of more than 80 years of daily weather in
                Milan, Tunis and Dubai: temperature anomalies, seasons,
                heat extremes and rainfall.</p>
            </div>
            <div>
                <h4>Data</h4>
                <p>Open-Meteo Historical Weather API</p>
                <p>ERA5 reanalysis, 1940 to today</p>
            </div>
            <div>
                <h4>Method</h4>
                <p>Baseline period 1991–2020</p>
                <p>Linear trends with scipy</p>
            </div>
        </div>
        <div class="bottom">Built with Python, pandas, numpy, scipy,
        matplotlib and Streamlit.</div>
    </div>
    """, unsafe_allow_html=True)


@st.cache_data
def load_city(city):
    """Load the daily data of one city (cached by Streamlit).

    Parameters
    ----------
    city : str
        Display name of the city, for example "Milan".

    Returns
    -------
    pandas.DataFrame
        The daily data, with a datetime "date" column.
    """
    return load_weather_data(CITY_FILES[city])


@st.cache_data
def load_complete_city(city):
    """Load one city, keeping only the complete years (cached)."""
    return keep_complete_years(load_city(city))


@st.cache_data
def city_anomalies(city):
    """Annual temperature anomaly of one city, complete years only (cached)."""
    return annual_anomaly(load_complete_city(city))


def load_or_stop(loader, *args):
    """Call a loading function and stop the page with a message on error.

    Parameters
    ----------
    loader : callable
        Function that loads data, for example load_city.
    *args
        Arguments passed to the loader.

    Returns
    -------
    object
        What the loader returns.
    """
    try:
        return loader(*args)
    except FileNotFoundError:
        st.error(
            "The weather data has not been downloaded yet. "
            "Run `python download_data.py` in the project folder, "
            "then reload this page."
        )
        st.stop()


def show_chart(fig):
    """Display a matplotlib figure in the page, then free its memory."""
    st.pyplot(fig, width="stretch")
    plt.close(fig)
