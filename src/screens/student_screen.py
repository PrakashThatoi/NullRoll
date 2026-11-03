import streamlit as st
from src.ui.base_layout import style_base_layout , style_background_dashboard
from src.components.header import header_dashbord 
from src.components.footer import footer
import numpy as np
from PIL import Image  , ImageOps
import time
from src.pipelines.face_pipeline import predict_attendance , get_face_embeddings , train_classifier , load_dlib_models , get_trained_model
from src.pipelines.voice_pipeline import get_voice_embedding
from src.database.db import get_all_students , create_student



def student_screen():
    style_background_dashboard()
    style_base_layout()
    register()

def student_dashboard():
    st.header("Dashb board here ....")

def register():
    show_registration = False
    if "student_data" in st.session_state :
        student_dashboard()
        return
    c1 , c2 = st.columns(2 , vertical_alignment='top' , gap='xxlarge')

    with c1 :
        header_dashbord()

    with c2 :
        if st.button("Back to Home " , type= 'secondary' , key='loginbackbtn' , shortcut='control+backspace' ):
            st.session_state['login_type'] = None
            st.rerun()

    st.header("Login Using Face ID.",width="content" )

    st.space(size="small")

    photo_source = st.camera_input("Center your Face .")

    if photo_source :
         img = np.array(Image.open(photo_source).convert("RGB"))
         with st.spinner("AI is scanning...."):
             detected , all_ids , num_faces = predict_attendance(img)

             if num_faces == 0 :
                 st.error("Face not found .")
             elif num_faces > 1:
                 st.error("Multiple faces found . ")
             else:
                 if detected :
                     student_id = list(detected.keys())[0]
                     all_students = get_all_students()
                     student = next((s for s in all_students if str(s['student_id']) == str(student_id)),None)

                     if student :
                         st.session_state.is_login = True
                         st.session_state.role = "student"
                         st.session_state.student_data = student

                         st.toast(f"Welcome Back {student.get('name')}")
                         time.sleep(1)
                         st.rerun()
                 else:
                     st.info("Face not recognized")
                     show_registration = True
    if show_registration:
        st.header("Register new profile .")
        new_name = st.text_input("Enter your name :")

        st.subheader("Optional : Voice Enrollment ")
        st.info("Enroll yourself for voice only attendance")

        try: 
            audio_data = st.audio_input("Record a short phase like : I am present , My name is Prakash")
        except Exception :
            st.error("Voice data failed .")
        
        if st.button("Create Account " , type = "primary" , width = "stretch"):
            if new_name:
                with st.spinner("Creating profile..."):
                    img = np.array(Image.open(photo_source))
                    encodings = get_face_embeddings(img)

                    if encodings :
                        face_embd = encodings[0].tolist()
                        voice_embd = None
                        if voice_embd:
                            print("here is the problem")
                            voice_embd = get_voice_embedding(audio_data.read())
                            print(f"voice embedd : {voice_embd}")
                        responce_data = create_student(new_name , face_embd , voice_embd)

                        if responce_data:
                            train_classifier()
                            st.session_state.is_login = True
                            st.session_state.role = "student"
                            st.session_state.student_data = responce_data[0]

                            st.toast(f"Profile Create , Hi {new_name}")
                            time.sleep(1)
                            st.rerun()
                    else:
                        st.error("Could not capture your picture")

            else:
                st.warning("Please Enter Your Name")

    footer()