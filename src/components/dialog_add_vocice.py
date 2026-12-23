import streamlit as st
from src.database.config import supabase
from src.pipelines.voice_pipeline import process_bulk_audio
from datetime import datetime
import pandas as pd
from src.components.dialog_attendance_result import voice_attendance_result_dialog

@st.dialog("voice attendance")
def add_voice_dialog(selected_subject_id):
    class_voice = st.audio_input("Record the voices :")

    if st.button("analyze voice "):
        with st.spinner ("Processing given audio "):
            students_res = supabase.table("subject_students").select("* , students(*)").eq('subject_id' , selected_subject_id).execute()
            enrolled_students = students_res.data
            if not enrolled_students :
                st.error("No student enrolled in the Subject.")
                return
            student_dict = {
                s['students']['student_id'] : s['students']['voice_embedd']
                for s in enrolled_students if s['students'].get("voice_embedd")
            }
            if not student_dict :
                st.error("No students registered for the voice attendance .")
                return

            audio_byte = class_voice.read()
            if not audio_byte :
                st.error("NO Audion avialable .")
                return
            
            detected_scores = process_bulk_audio(audio_bytes= audio_byte , candidates_dict=student_dict)

            result  , attendance_to_log = []  , []
            current_time_stamp = datetime.now().strftime("%Y-%m-%dT%H:%M:%S")

            for node in enrolled_students :
                student = node['students']
                scores = detected_scores.get(int(student['student_id']) , 0.0)
                is_present = bool(scores > 0)

                result.append({
                    "Name" : student['name'] , 
                    "Student_id" :student['student_id'] , 
                    "Score" : scores if is_present else "_" ,
                    "Status" : "✅present" if is_present else "❌absent"
                })

                attendance_to_log.append({
                    'student_id' : student['student_id'] ,
                    'subject_id' : selected_subject_id , 
                    'timestamp' : current_time_stamp , 
                    "is_present" : is_present
                })
            st.session_state.audio_result = (pd.DataFrame(result) , attendance_to_log)

        if st.session_state.get("audio_result") :
            st.divider()
            audio_results  , log = st.session_state.audio_result
            voice_attendance_result_dialog(audio_results , log)


            


            
    
    