import streamlit as st
import pandas as pd

data = {
    "이름": ["김철수", "이영희", "박지민", "최동훈", "정수진"],
    "점수": [85, 92, 78, 88, 95],
    "합격여부": ["Pass", "Pass", "Fail", "Pass", "Pass"]
}

df = pd.DataFrame(data)

st.subheader("st.dataframe()")
st.dataframe(df)

st.subheader("st.table()")
st.table(df)

st.subheader("st.data_editor()")

edited_df = st.data_editor(df)

st.subheader("오늘의 지표")

col1, col2 = st.columns(2)

with col1:
    st.metric("오늘의 방문자 수", "1,250명", delta="120명")

with col2:
    st.metric("이번 달 지출", "450,000원", delta="-50,000원")