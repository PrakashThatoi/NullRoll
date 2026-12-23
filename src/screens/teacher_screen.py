import streamlit as st
import numpy as np
import pandas as pd
from src.ui.base_layout import style_base_layout , style_background_dashboard
from src.components.header import header_dashbord 
from src.components.footer import footer
from src.database.db import check_teacher_exist , create_teacher ,teacher_login ,give_teacher_subjects , get_attendance_record
import time
from src.components.dialog_create_subject import create_subject_dialog
from src.components.subject_card import subject_card
from src.components.dialog_share_subject import share_subject_dialog
from src.components.dialog_add_photos import add_photo_dialog
from src.components.dialog_add_vocice import add_voice_dialog
from src.pipelines.face_pipeline import predict_attendance
from src.database.config import supabase
from datetime import datetime
from src.components.dialog_attendance_result import image_attendance_result_dialog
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



def teacher_tab_attendance_records():
    st.header("Attendance Record ")
    teacher_id = st.session_state.user_data.get('teacher_id')
    res = get_attendance_record(teacher_id)

    if not res :
        return
    data = []
    for r in res :
        ts = r.get("timestamp")

        data.append({
            "ts_group":ts.split(".")[0] if ts else None,
            "Time" : datetime.fromisoformat(ts).strftime("%Y-%m-%d %I:%m %p") if ts else None,
            "Subject": r['subjects']["name"] , 
            "subject_code" : r['subjects']["subject_code"],
            "Is_present" : bool(r.get("is_present" , False))
        })

    df = pd.DataFrame(data)

    summary = (
        df.groupby(["ts_group" , "Time" , "Subject" , "subject_code" , "Is_present"])
        .agg(
            present_students = ("Is_present" , "sum"),
            total_students = ("Is_present" , 'count')
        )
        .reset_index()
    )

    summary["Attendance Stats"]  = (
        "✅ " + summary['present_students'].astype("str") +" / " +summary['total_students'].astype("str")
    )
    final_df = (summary.sort_values(by="ts_group" ) 
                [['Time' ,'Subject' , 'subject_code' , 'Attendance Stats' ]]
            )
    st.dataframe(final_df)
def teacher_tab_manage_subject():
    teacher_id = st.session_state.user_data['teacher_id']
    col1 , col2 = st.columns(2)
    with col1 :
        st.header("Manage Subjects")
    with col2 :
        if st.button("create new sub " , width="stretch"):
            create_subject_dialog(teacher_id)

    # List all Subjects 
    subjects  = give_teacher_subjects(teacher_id)
    if subjects :
        for sub in subjects:
            stats = [
                ("🫂","students" , sub["total_students"]),
                ("🕰️","classes" , sub["total_classes"])
            ]
            def share_btn():
                if st.button(f"Share code : {sub['name']} " , key = f"share_{sub['subject_code']}" , icon=":material/share:"):
                    share_subject_dialog(sub["name"] , sub["subject_code"])
                st.space()

            subject_card(
                name = sub["name"] , 
                code = sub["subject_code"] , 
                section = sub["section"] , 
                stats = stats , 
                footer_callback = share_btn
            )

    
def teacher_tab_take_attendance():
    teacher_id = st.session_state.user_data.get("teacher_id")
    st.header("Take the Attendance.")

    if "attendance_image" not in st.session_state :
        st.session_state.attendance_image = []
        

    subjects = give_teacher_subjects(teacher_id=teacher_id)

    if not subjects :
        st.warning("You have not created any subjects yet ! please create one to begin .")
        return

    subject_options = {f"{s['name']} - {s['subject_code']}" : s['subject_id'] for s in subjects}

    if "attendance_type" not in st.session_state:
        st.session_state.attendance_type = 'image'
    col1 , col2 = st.columns(2)
    with col1 :
        type1 = "primary" if st.session_state.attendance_type == "image" else "tertiary"
        if st.button("Image Attendance" , width = "stretch" , type = type1):
            st.session_state.attendance_type = "image"
            st.rerun()
    with col2 :
        type2 = "primary" if st.session_state.attendance_type == "voice" else "tertiary"
        if st.button("Voice Attendance" , width = "stretch" , type = type2):
            st.session_state.attendance_type = "voice"
            st.rerun()

    if st.session_state.attendance_type == 'image':

        col1 , col2 = st.columns([3,1] , vertical_alignment="bottom")

        with col1 :
            selected_subject_label = st.selectbox("Select Subjects" , options= list(subject_options.keys()))

        with col2 :
            if st.button("Add photos" ,type = "primary" , width="stretch" , icon = ":material/photo_prints:"):
                add_photo_dialog()

        st.divider()

        if st.session_state.attendance_image :
            st.header("Added Photos :")
            image_cols = st.columns(4)

            for idx , img  in enumerate(st.session_state.attendance_image):
                with image_cols[idx % 4]:
                    st.image(img , caption= f"Picture {idx+1}" , width = 'stretch')
            c1 , c2   = st.columns(2)

            with c1 :
                if st.button("clear all photos" , width= "stretch" , type = 'tertiary' , icon = ':material/delete:'):
                    st.session_state.attendance_image = []
                    st.rerun()

            with c2 :
                if st.button("Run face analysis" , width= "stretch" , type = 'secondary' , icon = ':material/analytics:'):
                    with st.spinner("Deep scanning Class room photos "):
                        all_detected_ids = {}

                        for idx , img in enumerate(st.session_state.attendance_image):
                            img_np = np.array(img.convert("RGB"))
                            detected , _ , _ = predict_attendance(img_np)

                            if detected :
                                for sid in detected.keys():
                                    student_id = int(sid)
                                    all_detected_ids.setdefault(student_id , []).append(f'Photo {idx+1}')

                        all_enrolled_res = supabase.table("subject_students").select("* , students(*)").eq("subject_id" , subject_options.get(selected_subject_label)).execute()
                        all_enrolled_student = all_enrolled_res.data

                        if not all_enrolled_student :
                            st.warning("No students Enrolled in the subject")
                        else:
                            result  , attendance_to_log = []  , []
                            current_time_stamp = datetime.now().strftime("%Y-%m-%dT%H:%M:%S")

                            for node in all_enrolled_student :
                                student = node['students']
                                sources = all_detected_ids.get(int(student['student_id']) , [])
                                is_present = len(sources) > 0

                                result.append({
                                    "Name" : student['name'] , 
                                    "Student_id" :student['student_id'] , 
                                    "Source" : sources if is_present else "_" ,
                                    "Status" : "✅present" if is_present else "❌absent"
                                })

                                attendance_to_log.append({
                                    'student_id' : student['student_id'] ,
                                    'subject_id' : subject_options.get(selected_subject_label) , 
                                    'timestamp' : current_time_stamp , 
                                    "is_present" : is_present
                                })

                            image_attendance_result_dialog(pd.DataFrame(result) , attendance_to_log)

    else:
        col1 , col2 = st.columns([2,1] , vertical_alignment= "bottom")
        with col1 :
            selected_subject_label = st.selectbox("Select Subjects" , options= list(subject_options.keys()))
            sub_id = subject_options.get(selected_subject_label)

        with col2:
            if st.button("Record voices" ,type = "primary" , width="stretch" , icon = ":material/graphic_eq:"):
                add_voice_dialog(sub_id)
        
        st.divider()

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



def teacher_dashboard():
    if "user_data" not in st.session_state:
        st.toast("You have successfully logged out . ")
        login()
        return
    
    teacher_data = st.session_state.user_data
    c1 , c2 = st.columns(2 , vertical_alignment='top' , gap='xxlarge')
    
    with c1 :
        header_dashbord()

    with c2 :
        st.header(f"Hi {teacher_data['name']} welcome back", text_alignment="center")
        if st.button("Lgout " , type= 'secondary' , key='loginbackbtn' , shortcut='control+backspace',icon=":material/home:" ):
            st.session_state['is_login'] = False
            del st.session_state.user_data
            st.rerun()

    st.space()

    if "current_teacher_tab" not in st.session_state:
        st.session_state.current_teacher_tab = 'take_attendance'
    tab1 , tab2 , tab3 = st.columns(3)

    with tab1 :
        type1  = 'primary' if  st.session_state.current_teacher_tab == 'take_attendance' else 'tertiary'
        if st.button("Take attendance " ,  width='stretch' , icon=':material/ar_on_you:' , type= type1):
            st.session_state.current_teacher_tab = 'take_attendance'
            st.rerun()
    with tab2 :
        type2  = 'primary' if  st.session_state.current_teacher_tab == 'manage_subject' else 'tertiary'
        if st.button("Manage subjects " ,  width='stretch' , icon=':material/book_ribbon:' , type= type2):
            st.session_state.current_teacher_tab = 'manage_subject'
            st.rerun()
    with tab3 :
        type3  = 'primary' if  st.session_state.current_teacher_tab == 'attendance_records' else 'tertiary'
        if st.button("Attendance records" ,  width='stretch' , icon=':material/cards_stack:' , type = type3):
            st.session_state.current_teacher_tab = 'attendance_records'
            st.rerun()

    st.space(size="small")

    if st.session_state.current_teacher_tab == "take_attendance":
        teacher_tab_take_attendance()
    if st.session_state.current_teacher_tab == "manage_subject":
        teacher_tab_manage_subject()
    if st.session_state.current_teacher_tab == "attendance_records":
        teacher_tab_attendance_records()