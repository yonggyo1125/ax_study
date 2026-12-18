import streamlit as st
import datetime as dt

st.header("회원가입")

with st.form("sign_up_form"):
    st.text_input("이메일", key="email", placeholder="이메일을 입력하세요.")
    st.text_input("회원명", key="name" placeholder="회원명을 입력하세요.")
    st.text_input("비밀번호", key="password", type='password', placeholder="비밀번호를 입력하세요.")
    st.text_input("비밀번호 확인", key="confirm_password" type="password")
    st.text_area("자기소개", key="introduction")
    # age = st.number_input("나이", min_value=0, max_value=120, step=1)
    
    st.slider("나이", key="age", min_value=0, max_value=120, step=1)

    st.multiselect("취미 선택", key="hobby", options=["독서", "운동", "요리"])

    # gender = st.radio("성별 선택", options=["여성", "남성"])
    st.select_slider("성별 선택", key="gender", options=["여성", "남성", "남/여"])

    st.date_input("생년월일을 선택", dt.date.today(), key="birth_dt")

    st.divider()
    st.checkbox("회원 가입 약관에 동의합니다.", key="terms_agree")

    
    submit_button = st.form_submit_button("가입하기")

if submit_button: # 양식이 제출되었다면
    if not email or not email.strip():
        st.warning("이메일을 입력하세요.")
        st.stop()


    st.success("가입되었습니다!")