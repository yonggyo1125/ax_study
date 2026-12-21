import streamlit as st

tab1, tab2, tab3 = st.tabs(["메뉴1", "메뉴2", "메뉴3"])

with tab1:
    st.subheader("메뉴1....")

with tab2:
    st.subheader("메뉴2....")

with tab3:
    st.subheader("메뉴3....")


with st.expander("Q. 질문1..."):
    st.write("A. 질문 1에 대한 답변....")