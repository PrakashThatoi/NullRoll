import numpy as np 
import streamlit as st
import io
import librosa
from resemblyzer import VoiceEncoder , preprocess_wav


@st.cache_resource
def load_voice_encodder():
    return VoiceEncoder()

def get_voice_embedding(audio_bytes):
    try:
        encoder = load_voice_encodder()

        audio , sr = librosa.load(io.BytesIO(audio_bytes) , sr = 16000)
        wav = preprocess_wav(audio)
        embedding = encoder.embed_utterance(wav)
        print(embedding)
        return embedding.tolist()
    except Exception as e:
        st.error("Voice Recognition Error")
        print(e)
        return None


def identify_speaker(new_embed , candidates_dict , threshold = 0.65):
    if new_embed is None or not candidates_dict : 
        return None , 0.0

    best_sid = None
    best_score = -1.0

    for sid , stored_embedding in candidates_dict.items():
        if stored_embedding:
            similarity = np.dot(new_embed , stored_embedding)
            if similarity > best_score :
                best_score  = similarity
                best_sid = sid

    if best_score >= threshold :
        return best_sid , best_score
    return None , best_score


def process_bulk_audio(audio_bytes , candidates_dict , threshold = 0.65):
    try:
        encoder = load_voice_encodder()
        audio , sr = librosa.load(io.BytesIO(audio_bytes) , sr = 16000)
        segments = librosa.effects.split(audio , top_db = 30)
        identified_res = {}

        for start , end in segments :
            if (end-start) < sr * 0.5:
                continue
            segment_audio = audio[start:end]
            wav = preprocess_wav(segment_audio)
            embedding = encoder.embed_utterance(wav)

            sid , score = identify_speaker(embedding , candidates_dict , threshold)

            if sid and score >= threshold:
                if sid not in identified_res  or score > identified_res[sid]:
                    identified_res[sid] = score
        return identified_res

    except Exception as e :
        st.error("Bulk process error")
        st.write(e)
        return {}