import streamlit as st
from src.ui.base_layout import style_base_layout , style_background_dashboard

def student_screen():
    st.header("Hello Bachhoo")
    style_background_dashboard()
    style_base_layout()
    if st.button("Back"):
        st.session_state['login_type'] = None
        st.rerun()