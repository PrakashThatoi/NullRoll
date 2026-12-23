from src.database.config import supabase
import bcrypt
import streamlit as st


def hash_pass(password):
    return bcrypt.hashpw(password.encode() ,bcrypt.gensalt()).decode()


def check_teacher_exist(username):
    response = supabase.table('teachers').select('userid').eq("userid",username).execute()
    return len(response.data)>0

def create_teacher(username , password , name ):
    data = {
        "userid" : username,
        "password" : hash_pass(password),
        "name" : name
    }

    response = supabase.table("teachers").insert(data).execute()

    return response.data


def check_pass(password , hash_password):
    return bcrypt.checkpw(password.encode() , hash_password.encode())

def teacher_login(username , password):
    try:
        res = supabase.table("teachers").select("*").eq("userid",username).execute()
    except Exception as e:
        st.error("Data base connection problem .")
        
    if res.data:
        teacher = res.data[0]
        if check_pass(password, teacher["password"]):
            return teacher
        return None


def get_all_students():
    response = supabase.table('students').select("*").execute()
    return response.data

def create_student(new_name , face_embedding , voice_embedding = None):
    data = {"name" : new_name , "face_embedd" : face_embedding  , "voice_embedd" : voice_embedding}
    try :
        response = supabase.table("students").insert(data).execute()
        return response.data
    except Exception as e:
        st.error(e)

def create_subject(sub_code , sub_name , section , teacher_id):
    data = {
        'subject_code':sub_code , 
        "name" : sub_name , 
        "section" : section , 
        "teacher_id" : teacher_id
    }
    try:
        response = supabase.table('subjects').insert(data).execute()
        return response.data
    except Exception as e :
        st.error(f"Subject Insertion error : {e}")

def give_teacher_subjects(teacher_id):
    response = supabase.table("subjects").select(" * , subject_students(count) , attendance_logs(timestamp)").eq("teacher_id" , teacher_id).execute()
    subjects = response.data

    for subject in subjects :
        subject['total_students'] = subject.get("subject_students" , [{}])[0].get("count" , 0) if subject.get("subject_students") else 0
        attendance = subject.get("attendance_logs" , [])
        uniq_sessions = len(set(log['timestamp'] for log in attendance))
        subject["total_classes"] = uniq_sessions

        subject.pop("subject_students" , None)
        subject.pop("attendance_logs" , None)

    return subjects

def enroll_student_to_subject(student_id , subject_id):
    data = {
        "student_id" : student_id ,
        "subject_id" : subject_id
    }
    res = supabase.table("subject_students").insert(data).execute()

    return res.data


def unenroll_student_to_subject(student_id , subject_id):
    
    res = supabase.table("subject_students").delete().eq('student_id' , student_id).eq("subject_id" , subject_id).execute()

    return res.data

def get_student_subjects(student_id):
    res = supabase.table("subject_students").select('*, subjects(*)').eq("student_id" , student_id).execute()
    return res.data

def get_student_attendance(student_id):
    res = supabase.table("attendance_logs").select('*, subjects(*)').eq("student_id" , student_id).execute()
    return res.data

def create_attendance(logs):
    res = supabase.table("attendance_logs").insert(logs).execute()
    return res.data

def get_attendance_record(teacher_id):
    res = supabase.table("attendance_logs").select("* , subjects!inner(*)").eq('subjects.teacher_id' , teacher_id).execute()
    return res.data
