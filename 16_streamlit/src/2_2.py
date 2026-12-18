import streamlit as st

st.header("로그인")

with st.form("login-form"):
    st.text_input("이메일", key="email", type="email")
    st.text_input("비밀번호", key="password", type="password")

    st.checkbox("이메일 저장", key="save_email")

    submit_button = st.form_submit_button("로그인")

if submit_button:
    st.success("로그인 성공! 반갑습니다.")
    st.json(st.session_state)
