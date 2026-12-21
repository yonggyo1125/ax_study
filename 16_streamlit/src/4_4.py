import time
import streamlit as st

# with st.spinner("처리중 입니다... 잠시만 기다려주세요."):
#     time.sleep(3)

#     st.success("처리 완료!")


# progress_bar = st.progress(0) # 진행률 0

# for percent in range(1, 101):
#     time.sleep(0.02)

#     progress_bar.progress(percent)

# 세부 작업 내역을 펼쳐서 확인할 수 있는 상태 상자 - st.status
# with st.status("설치를 진행하고 있습니다...", expanded=True) as status:
#     st.write("1단계 설치...")
#     time.sleep(1)

#     st.write("2단계 설치...")
#     time.sleep(1)

#     st.write("3단계 설치...")
#     time.sleep(1)

#     status.update(label="설치가 완료되었습니다.", state="complete", expanded=False)


# st.toast("설치 완료!")

if st.button("st.balloons()"):
    st.balloons()

if st.button("st.snow()"):
    st.snow()