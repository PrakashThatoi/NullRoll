import streamlit as st
from src.ui.base_layout import style_base_layout , style_background_dashboard
from src.components.header import header_dashbord 
from src.components.footer import footer

def teacher_screen():
    style_background_dashboard()
    style_base_layout()

    if "teacher_login_type" not in st.session_state or st.session_state.teacher_login_type == "login" :
        login()
    elif st.session_state.teacher_login_type == "register":
        register()
    
    footer()

def register():
    c1 , c2 = st.columns(2 , vertical_alignment='top' , gap='xxlarge')

    with c1 :
        header_dashbord()

    with c2 :
        if st.button("Back to Home " , type= 'secondary' , key='loginbackbtn' , shortcut='control+backspace' ):
            st.session_state['login_type'] = None
            st.rerun()

    st.header("Register Your Teacher Profile .",width="content" )

    st.space(size="small")

    teacher_username = st.text_input("Enter Username:",placeholder="@prakash")
    teacher_name = st.text_input("Enter Your Name:",placeholder="Prakash Thatoi")
    teacher_password = st.text_input("Enter Password:",type="password",placeholder="Password")
    cnf_password = st.text_input("Confirm Your Password:",type="password",placeholder="Password")

    st.divider()

    bc1 , bc2 = st.columns(2)
    with bc1 :
        st.button("Register" , icon=":material/passkey:" , shortcut="control+enter" , width="stretch")

    with bc2 :
        if st.button("Login Insted" , icon=":material/passkey:" , width="stretch" , type="primary"):
            st.session_state.teacher_login_type = "login"
            st.rerun()

def login():
    c1 , c2 = st.columns(2 , vertical_alignment='top' , gap='xxlarge')

    with c1 :
        header_dashbord()

    with c2 :
        if st.button("Back to Home " , type= 'secondary' , key='loginbackbtn' , shortcut='control+backspace',icon=":material/home:" ):
            st.session_state['login_type'] = None
            st.rerun()

    st.header("Login using password .")

    st.space(size="medium")

    teacher_username = st.text_input("Enter Username:",placeholder="@prakash")
    teacher_password = st.text_input("Enter Password:",type="password",placeholder="Password")

    st.divider()

    bc1 , bc2 = st.columns(2)
    with bc1 :
        st.button("login" , icon=":material/passkey:" , shortcut="control+enter" , width="stretch")

    with bc2 :
        if st.button("Register Insted" , icon=":material/passkey:" , width="stretch" , type="primary"):
            st.session_state.teacher_login_type = "register"
            st.rerun()