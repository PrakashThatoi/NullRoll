import streamlit as st
from PIL import Image
@st.dialog("ADD or Upload photos")
def add_photo_dialog():
    st.write("add classroom photo to take the attendance")

    if "photo_tab" not in st.session_state :
        st.session_state.photo_tab = "camera"

    

    col1 , col2 = st.columns(2)

    with col1 :
        type_camera = "primary" if st.session_state.photo_tab == 'camera' else "tertiary"
        if st.button("camera" , type = type_camera , width = "stretch"):
            st.session_state.photo_tab = 'camera'
            #st.rerun()
        

    with col2 :
        type_upload = "primary" if st.session_state.photo_tab == 'upload' else "tertiary"
        if st.button("Upload picture" , type =type_upload , width = "stretch"):
            st.session_state.photo_tab = 'upload'  
            #st.rerun()  

    cam_photo = None
    upload_photos = None

    if st.session_state.photo_tab ==  'camera':
        cam_photo = st.camera_input("Take Snapshots" , key = "dilog_cam")
        if cam_photo :
            st.toast("Photo Captured !")


    if st.session_state.photo_tab ==  'upload':
        upload_photos = st.file_uploader("Upload class image" , type=["jpg" , 'png' , 'jpeg'] , accept_multiple_files= True , key = "dialog_upload")
        if upload_photos:
            st.toast("Photos uploaded successfully!")

    st.divider()
    if st.button("Done" ,type = 'primary'  ,  width="stretch"):
        if cam_photo :
            st.session_state.attendance_image.append(Image.open(cam_photo))
            print(len(st.session_state.attendance_image))
            
        if upload_photos :
            for f in upload_photos :
                st.session_state.attendance_image.append(Image.open(f))

        st.rerun()

    