import cv2
from src.pipelines.face_pipeline import get_face_embeddings
import streamlit as st
image = cv2.imread("test1.jpg")

if image is not None:

    image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

    embeddings = get_face_embeddings(image_rgb)

    print("Faces detected:", len(embeddings))

    for i, embedding in enumerate(embeddings):
        print(f"Face {i+1} embedding shape:", embedding.shape)
        print("Embedding generated:", len(embedding) == 128)

else:
    print("Image not loaded!")