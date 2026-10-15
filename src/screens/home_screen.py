import streamlit as st
from src.components.header import header_home
from src.components.footer import footer
from src.ui.base_layout import style_base_layout , style_background_home


def home_screen():
    style_base_layout()
    style_background_home()
    header_home()
    col1 , col2 = st.columns(2)
    with col1 :
        st.header("I am student")
        st.image("icons/student_img (1).png",width=120)
        if st.button("Student" , type="primary"):
            st.session_state['login_type']= 'student'
            st.rerun()
    with col2 :
        st.header("I am Teacher")
        st.image(image = 'icons/teacher_img.png',width=120)
        if st.button("Teacher" , type= "primary" ):
            st.session_state['login_type'] = "teacher"
            st.rerun()
    footer()
        
