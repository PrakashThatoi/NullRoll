import streamlit as st
from src.ui.base_layout import style_base_layout , style_background_dashboard

def teacher_screen():
    st.header("Hello Teachers ")
    style_background_dashboard()
    style_base_layout()
    if st.button("Back"):
        st.session_state['login_type'] = None
        st.rerun()
