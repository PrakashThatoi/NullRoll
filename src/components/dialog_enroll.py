import streamlit as st
from src.database.db import enroll_student_to_subject
from src.database.config import supabase
import time 

@st.dialog("Enroll in subject")
def enroll_dialog():
    st.write("Enter the the Subject code to get enrolled")

    join_code = st.text_input("Enter the subject code :" , placeholder="CS0001")
    if st.button("Enroll now" , type= "primary" , width="stretch"):
        if join_code:
            res = supabase.table("subjects").select('subject_id','subject_code' , 'name').eq('subject_code' , join_code).execute()

            if res.data :
                subject = res.data[0]
                student_id = st.session_state.student_data["student_id"]

                check = supabase.table("subject_students").select("*").eq("subject_id" , subject["subject_id"]).eq('student_id' , student_id).execute()
                if check.data :
                    st.warning(f"You have already enrolled in the subject {subject['name']}")
                else:
                    enroll_student_to_subject(student_id , subject['subject_id'])
                    st.success("Successfull Enrolled :)")
                    time.sleep(1)
                    st.rerun()

        else:
            st.warning("Please Enter the subject code to proceed.")

    