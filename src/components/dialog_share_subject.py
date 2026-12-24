import streamlit as st 
import segno 
import io

@st.dialog("Share class link")
def share_subject_dialog(name , code ):
    app_domain = "https://nullroll.streamlit.app"
    join_url = f"{app_domain}/?join-code={code}"

    st.header("Scan to join.....")

    qr = segno.make(join_url)
    out = io.BytesIO()

    qr.save(out , kind = "png" , scale = 10 , border = 1)

    col1 , col2 = st.columns(2)

    with col1 :
        st.markdown("### copy link")
        st.code(join_url , language="text")
        st.code(code ,  language="text")
        st.info("copy this link to share on whatsapp or email")
    with col2 :
        st.markdown("### Scan to Join ...")
        st.image(out.getvalue() , width="stretch", caption="qr for class join")