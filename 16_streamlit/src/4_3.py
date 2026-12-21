import streamlit as st

with st.popover("상세옵션"):
    st.checkbox("옵션1")
    st.checkbox("옵션2")
    st.checkbox("옵션3")

@st.dialog("중요 공지사항")
def show_notice():
    st.subheader("공지사항")
    st.write("12.25은 정상 수업합니다.")

if st.button("공지사항 확인"):
    show_notice()