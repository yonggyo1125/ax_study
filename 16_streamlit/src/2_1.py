import streamlit as st

st.header("회원가입")

with st.form("sign_up_form"):
    email = st.text_input("이메일", placeholder="이메일을 입력하세요.")
    name = st.text_input("회원명", placeholder="회원명을 입력하세요.")
    password = st.text_input("비밀번호", type='password', placeholder="비밀번호를 입력하세요.")
    confirm_password = st.text_input("비밀번호 확인", type="password")
    intro = st.text_area("자기소개")

    submit_button = st.form_submit_button("가입하기")

if submit_button: # 양식이 제출되었다면
    st.success("가입되었습니다!")