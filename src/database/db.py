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
    res = supabase.table("teachers").select("*").eq("userid",username).execute()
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