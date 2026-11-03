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
        embedding = student.get("face_embedd")
        if embedding:
            X.append(np.array(embedding))
            y.append(student.get("student_id"))

    if len(X) == 0 :
        return None

    clf = SVC(kernel="linear" , class_weight="balanced" , probability=True)

    try : 
        clf.fit(X,y)
    except ValueError:
        pass

    return {"clf" : clf , "X" : np.array(X) , "y" : np.array(y)}

def train_classifier():
    st.cache_resource.clear()
    model_data = get_trained_model()
    return bool(model_data)
def predict_attendance(class_image):
    encodings = get_face_embeddings(class_image)
    detected_student = {}

    model_data = get_trained_model()

    if not model_data : 
        print("this is from not part")
        return detected_student , [] , len(encodings)

    clf = model_data['clf']
    X_train = model_data['X']
    y_train = model_data['y']

    all_students = sorted(list(set(y_train)))

    for encoding in encodings :
        if len(all_students) >= 2 :
            predicted_id = clf.predict([encoding])[0]
        else :
            predicted_id = all_students[0]

        student_indices = np.where(y_train.astype(str) == str(predicted_id))[0]
        student_embeddings = X_train[student_indices]

        distances = np.linalg.norm(student_embeddings - encoding , axis= 1)
        best_match_score = np.min(distances) if len(distances) > 0 else 1.0

        resemblence_threshold = 0.6
        
        if best_match_score <= resemblence_threshold : 
            detected_student[predicted_id] = True

    return detected_student , all_students , len(encodings)