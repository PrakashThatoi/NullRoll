import streamlit as st

def header_home():
    logo_url = "https://i.ibb.co/YTYGn5qV/logo.png"

    st.markdown(f'''
        <div style = "display:flex ; flex-direction:column; align-items:center ; justfy-content:center; margin:10px 0;"> 
            <img src ="{logo_url}" style = "height:100px;"/>
            <h1 style="color:#E0E3FF;">SNAP</br>CLASS</h1>
        </div>
    ''',unsafe_allow_html=True)

def header_dashbord():
    logo_url = "https://i.ibb.co/YTYGn5qV/logo.png"
    
    st.markdown(f'''
        <div style = "display:flex ; justify-content:center; gap :8px ; align-items : center ;"> 
            <img src ="{logo_url}" style = "height:100px;"/>
            <h2 style="  color: #5865ED ;">SNAP</br>CLASS</h2>
           </div>
        ''',unsafe_allow_html=True)