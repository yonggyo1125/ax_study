import streamlit as st

st.sidebar.title("왼쪽 메뉴...")
st.sidebar.button("사이드바 버튼")


col1, col2 = st.columns(2)

with col1:
    st.subheader("Col1")

with col2:
    st.subheader("Col2")


# 여러 위젯 요소를 묶어주는 상자 st.container

box = st.container(border=True)

with box:
    st.info("st.container() 영역")
    st.button("버튼1")

# 지금은 비워있지만 추후에 결과물이 들어갈 자리 - st.empty()
placeholder = st.empty()

if st.button("버튼2"):
    placeholder.success("처리 완료!")
