import streamlit as st
from src.ui.base_layout import style_base_layout , style_background_dashboard
from src.components.header import header_dashbord 
from src.components.footer import footer
from src.database.db import check_teacher_exist , create_teacher ,teacher_login
import time

def teacher_screen():
    style_background_dashboard()
    style_base_layout()
    if "is_login" in st.session_state:
        teacher_dashboard()
    elif "teacher_login_type" not in st.session_state or st.session_state.teacher_login_type == "login" :
        login()
    elif st.session_state.teacher_login_type == "register":
        register()
    
    footer()


def teacher_dashboard():
    st.header(f"Hi {st.session_state.user_data['name']} welcome back", text_alignment="center")


def register_teacher(teacher_name , teacher_password, cnf_password , teacher_username):
    if not teacher_password or not teacher_username or not teacher_name or not cnf_password:
        return False , "All fields must be filled ."
    if check_teacher_exist(teacher_username):
        return False , "The User Namr already Taken."
    if teacher_password != cnf_password:
        return False , "Password does not match to your confirm password"
    try:
        create_teacher(username = teacher_username , password =teacher_password ,name= teacher_name )
        return True , "Successfully Registered , Now login ."
    except Exception as e:
        return False , e


def check_teacher_login(username , password):
    if  not username or not password:
        st.error("Must fill All Fields.")
        return False
    teacher = teacher_login(username , password)
    if teacher:
        st.session_state.role = "teacher"
        st.session_state.user_data = teacher
        st.session_state.is_login = True
        return True
    st.error("invalid username or password")
    return False

    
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
        if st.button("Register" , icon=":material/passkey:" , shortcut="control+enter" , width="stretch"):
            success , message = register_teacher(teacher_name , teacher_password, cnf_password , teacher_username)

            if success :
                st.success(message)
                time.sleep(2)
                st.session_state.teacher_login_type = "login"
                st.rerun()
            else:
                st.error(message)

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
        if st.button("login" , icon=":material/passkey:" , shortcut="control+enter" , width="stretch"):
            if check_teacher_login(teacher_username , teacher_password):
                    st.toast("Welcome Back " , icon=":material/waving_hand:")
                    time.sleep(2)
                    st.rerun()
            else:
                    st.error("Invalid user name or password .")

    with bc2 :
        if st.button("Register Insted" , icon=":material/passkey:" , width="stretch" , type="primary"):
            st.session_state.teacher_login_type = "register"
            st.rerun()