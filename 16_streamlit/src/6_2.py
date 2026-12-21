import streamlit as st

def show_dashboard():
    st.title("대시보드 화면")

def show_settings():
    st.title("설정 화면")

page_dashboard = st.Page(show_dashboard, title="대시보드")
page_settings = st.Page(show_settings, title="설정")

pg = st.navigation([page_dashboard, page_settings])

pg.run()