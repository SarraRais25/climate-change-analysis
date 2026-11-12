
import streamlit as st

st.set_page_config(
    page_title="Climate Change Analysis",
    page_icon="🌍",
    layout="wide"
)

pages = [
    st.Page("pages/dashboard.py", title="Dashboard", icon="🌍", default=True),
    st.Page("pages/data.py", title="Explore Data", icon="📂"),
    st.Page("pages/insights.py", title="Climate Insights", icon="📊"),
]

st.navigation(pages).run()
