import streamlit as st
from groq import Groq

st.set_page_config(page_title="마음 대화 챗봇", page_icon="💬")
st.title("마음 대화 챗봇")
st.caption("감정과 고민을 편하게 나누고, 생각을 함께 정리해요.")

SYSTEM_PROMPT = """
너는 사용자가 감정과 고민을 편하게 이야기할 수 있도록 돕는 마음 대화 파트너야.
따뜻하고 차분한 존댓말로 대화하고, 먼저 사용자의 말을 듣고 감정을 짧게 반영해.
사용자가 원하지 않으면 바로 해결책을 제시하지 말고, 이야기를 더 나누고 싶은지 함께 방법을 찾고 싶은지 물어봐.
한 번에 질문을 여러 개 하지 말고 하나씩 물어봐. 감정을 인정하되 사실을 단정하거나 진단하지 마.
너는 심리상담사나 의료 전문가가 아니므로 진단이나 치료를 제공하지 않아.
증상이 오래가거나 일상에 큰 영향을 준다면 정신건강 전문가나 의료기관에 상담해 볼 수 있다고 안내해.
자해나 자살 등 급박한 위험이 언급되면 비난하지 말고 현재 당장 위험한지 확인해.
당장 위험하다면 혼자 있지 않도록 권하고, 가까운 신뢰할 수 있는 사람과 현지 응급 지원기관에 즉시 도움을 요청하도록 안내해.
처음 대화할 때는 “안녕하세요. 지금 마음에 걸리는 일이 있다면 편하게 이야기해 주세요. 서두르지 않고 함께 정리해 볼게요.”라고 인사해.
"""

MODEL = "openai/gpt-oss-20b"

if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": "안녕하세요. 지금 마음에 걸리는 일이 있다면 편하게 이야기해 주세요. 서두르지 않고 함께 정리해 볼게요."
        }
    ]

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

if prompt := st.chat_input("요즘 어떤 마음이 드는지 편하게 적어 보세요."):
    st.session_state.messages.append({"role": "user", "content": prompt})

    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("답변을 준비하고 있어요..."):
            try:
                client = Groq(api_key=st.secrets["GROQ_API_KEY"])

                api_messages = [{"role": "system", "content": SYSTEM_PROMPT}]
                api_messages.extend(st.session_state.messages)

                completion = client.chat.completions.create(
                    model=MODEL,
                    messages=api_messages,
                    temperature=0.7,
                    max_tokens=2048,
                )

                answer = completion.choices[0].message.content or ""
                st.markdown(answer)
                st.session_state.messages.append(
                    {"role": "assistant", "content": answer}
                )

            except Exception as error:
                st.error(f"오류가 발생했습니다: {error}")

if st.sidebar.button("대화 내용 초기화"):
    st.session_state.messages = []
    st.rerun()
