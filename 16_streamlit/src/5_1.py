import streamlit as st

if 'user_count' not in st.session_state:
    st.session_state['user_count'] = 0


if st.button("+1"):
    st.session_state['user_count'] += 1

st.write(f"user_count: {st.session_state['user_count']:,}")


if 'theme_notice' not in st.session_state:
    st.session_state['theme_notice'] = '모드를 선택하세요.'

def handle_theme_change(num):
    selected_theme = st.session_state['theme']

    st.session_state['theme_notice'] = f"화면 테마가 {selected_theme}으로 전환되었습니다. num={num}"

st.selectbox(
    "화면 모드 선택",
    ["라이트 모드", "다크 모드", "시스템 기본값"],
    key='theme',
    on_change=handle_theme_change,
    # args=(10,)
    kwargs={'num': 100}
)

st.info(f"선택한 테마: {st.session_state['theme_notice']}")