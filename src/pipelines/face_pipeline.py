import numpy as np
import dlib
import face_recognition_models
from sklearn.svm import SVC
from src.database.db import get_all_students
import streamlit as st


@st.cache_resource
def load_dlib_models():
    detector = dlib.get_frontal_face_detector()

    sp = dlib.shape_predictor(
        face_recognition_models.pose_predictor_model_location()
    )

    facerec = dlib.face_recognition_model_v1(
        face_recognition_models.face_recognition_model_location()
    ) 

    return detector , sp , facerec

def get_face_embeddings(image_np):
    detector , sp , facerec = load_dlib_models()

    faces = detector(image_np , 1)

    encoding = []

    for face in faces :
        shape = sp(image_np , face)  # landmarks
        face_descriptor = facerec.compute_face_descriptor(image_np , shape , 1) # 128 dimension embeddings 
        encoding.append(np.array(face_descriptor))

        return encoding

@st.cache_resource
def get_trained_model():
    X = []
    y = []

    students_db = get_all_students()

    if not students_db :
        return None

    for student in students_db :
        embedding = student.get("face_embedding")
        if embedding:
            X.append(np.array(embedding))
            y.append(student.get("student_id"))

    if len(X) == 0 :
        return 0

    clf = SVC(kernel="linear" , class_weight="balanced" , probability=True)
    
    try : 
        clf.fit(X,y)
        return clf
    except ValueError:
        pass

    def train_classifier():
        st.cache_resource.clear()
        model_data = get_trained_model()
        return bool(model_data)
