import streamlit as st

def footer():
    st.markdown(f'''
        <div style = "display:flex ; flex-direction:column; align-items:center ; justfy-content:center; margin-top:100px;"> 
            <p style="font-weight:bold; color: #FFF; ">"Made with ❤️ by Prakash"</p>
        </div>
    ''',unsafe_allow_html=True)
