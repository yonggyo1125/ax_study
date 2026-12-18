import streamlit as st

st.title("AX1반 프로젝트")

st.header("주 제목")
st.subheader("부 제목")

st.text("TEXT 글....")
st.write("WRITE 글...")

st.divider()
st.caption("Chapter01 연습...")


markdown = """
    오늘은 **금요일**입니다.

    # 오늘 할일
    - 할일1
    - 할일2
"""

st.markdown(markdown)

code = """
def add(num1, num2):
    return num1 + num2
"""

st.code(code, language="python")

st.latex(r"E = mc^2")