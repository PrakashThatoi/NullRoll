import streamlit as st

def subject_card(name, code, section, stats=None, footer_callback=None):
    col1 , col2 = st.columns(2)
    with col1:
        style_con = "background: white; border-left: 8px solid #EB459E; padding: 25px; border-radius: 20px; border: 1px solid black !important; margin-bottom: 5px;"
        
        html = f'<div style="{style_con}">'
        html += f'<h3 style="color: #1e293b; font-size: 1.5rem; margin-top: 0;">{name}</h3>'
        html += f'<p style="color: #64748b; margin: 10px 0;"><span style="background: #e0e7ff; color: #3730a3; padding: 2px 8px; border-radius: 5px;">code: {code} || section: {section}</span></p>'
        
        if stats:
            html += '<div style="display: flex; gap: 12px; flex-wrap: wrap; margin-top: 15px;">'
            for icon, label, value in stats:
                html += f'<div style="display: inline-flex; align-items: center; gap: 4px; background: rgba(235, 69, 158, 0.1); padding: 5px 12px; border-radius: 12px; font-size: 0.9rem; width: fit-content;">{icon}<b>{value}</b> {label}</div>'
            html += '</div>'
            
        html += '</div>'
        
        st.html(html)
    with col2 :
        if footer_callback:
            footer_callback()