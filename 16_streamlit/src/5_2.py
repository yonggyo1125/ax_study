# import time
# import streamlit as st

# @st.cache_data
# #@st.cache_resource
# def load_cached_data():
    
#     time.sleep(3)

#     return ["사과", "바나나", "포도"]


# if st.button("캐시 데이터 불러오기"):
#     fruits = load_cached_data()

#     fruits.append("오렌지")

#     st.json(fruits)

# if st.button("캐시 비우기"):
#     load_cached_data.clear()

import streamlit as st
import time

st.title("2. 일부분만 새로고침하기")

# 화면 전체가 언제 마지막으로 새로고침 되었는지 전체 시간을 표시합니다.
st.write("화면 전체 업데이트 시간:", time.strftime("%H:%M:%S"))
st.divider()

# @st.fragment를 붙이면 이 함수 안의 내용(구역)만 따로 실행할 수 있습니다.
@st.fragment
def show_live_data():
    st.subheader("실시간 독립 구역")
    
    # 이 구역 안에서만 업데이트되는 시간을 따로 표시합니다.
    st.write("부분 업데이트 시간:", time.strftime("%H:%M:%S"))
    
    # 이 버튼을 누르면 화면 전체가 아닌, 이 함수(구역)만 다시 실행됩니다.
    if st.button("이 구역만 새로고침"):
        st.success("부분 새로고침이 부드럽게 완료되었습니다!")

# 위에서 만든 독립 구역 함수를 실행하여 화면에 보여줍니다.
show_live_data()