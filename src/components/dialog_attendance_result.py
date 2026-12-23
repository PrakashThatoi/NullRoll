import streamlit  as st 
from src.database.db import create_attendance

@st.dialog("Attendance Reports ")
def image_attendance_result_dialog(df , logs):
    st.write("Please review the Attendance before confirming")
    st.dataframe(df)

    col1 , col2 = st.columns(2)

    with col1 :
        if st.button("Discard" , width = "stretch" , type = 'secondary') :
            st.session_state.attendance_image = []
            st.rerun()
    with col2 :
        if st.button("Confirm & save" , width = 'stretch' , type = 'tertiary') : 
            try :
                create_attendance(logs)
                st.toast("Attendance taken successfully .")
                st.session_state.attendance_image = []
                st.rerun()
            except Exception as e :
                st.error('Sync failed')
                print(e)

def voice_attendance_result_dialog(df , logs):
    st.write("Please review the Attendance before confirming")
    st.dataframe(df)

    col1 , col2 = st.columns(2)

    with col1 :
        if st.button("Discard" , width = "stretch" , type = 'secondary') :
            st.session_state.audio_result = ()
            st.rerun()
    with col2 :
        if st.button("Confirm & save" , width = 'stretch' , type = 'tertiary') : 
            try :
                create_attendance(logs)
                st.toast("Attendance taken successfully .")
                st.session_state.audio_result = ()
                st.rerun()
            except Exception as e :
                st.error('Sync failed')
                print(e)
