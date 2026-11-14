import streamlit as st
from src.database.config import supabase
from src.database.db import enroll_student_to_subject
import time 


@st.dialog("Quick Enrollment")
def autoenroll_dialog(subcode):
    print("YOu are here")
    student_id = st.session_state.student_data.get("student_id")
    res = supabase.table('subjects').select('subject_id , name').eq('subject_code' , subcode).execute()
    if not res.data:
        st.error("subject code not found.")
        if st.button("close"):
            st.query_params.clear()
            st.rerun()
        return
    subject = res.data[0]

    check = supabase.table("subject_students").select("*").eq("subject_id" , subject["subject_id"]).eq('student_id' , student_id).execute()

    if check.data :
        st.info("You are Already Enrolled in the subject .")
        if st.button("Got it."):
            st.query_params.clear()
            st.rerun()
        return

    st.markdown(f"Would You like to enroll in {subject['name']} ??")

    col1 , col2 = st.columns(2)

    with col1 :
        if st.button("NO Thanks."):
            st.query_params.clear()
            st.rerun()
            return
    with col2 :
        if st.button("Yes! Enroll me."):
            res = enroll_student_to_subject(student_id , subject['subject_id'])
            if res:
                st.success("You are successfully enrolled !")
                st.query_params.clear()
                time.sleep(2)
                st.rerun()

            



