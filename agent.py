from langchain_core.messages import AIMessage, SystemMessage
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode

from tools import DOMAIN_TOOLS

SYSTEM_PROMPT = (
    "한국어로 답변하세요. 데이터 조회·계산·변경 요청은 해당 도구를 사용하세요. "
    "ID나 필수 입력이 빠지면 확인 질문을 하세요. 명시적으로 입력한 ID나 값을 임의로 "
    "바꾸지 마세요. 요청한 변경 도구는 한 번만 호출하세요. "
    "실행 결과를 받으면 답하고, 실패한 도구를 같은 입력으로 반복하지 마세요. "
    "변경 도구가 실패하면 값을 바꾸거나 중간 단계를 대신 실행하지 말고 실패 이유만 보고하세요."
)


def build_agent(model=None):
    # TODO(Q4): 도메인 함수를 Tool로 등록하고 ChatOpenAI에 bind_tools로 연결한다.
    tool_list = [tool(fn) for fn in DOMAIN_TOOLS]     #모델 함수 3개  > 도구 3개로 받음
    if model is None:                                 #모델이 없으면 ChatOpenAI로 생성
        model = ChatOpenAI(model="gpt-4o-mini")        #모델은 gpt-4o-mini로 생성

    llm = model.bind_tools(tool_list)                 #모델에 도구를 연결

    # TODO(Q4): MessagesState를 받아 모델을 호출하고 응답 메시지를 반환하는 노드를 작성한다.
    def call_model(state: MessagesState) -> dict:                               # 딕셔너리를 돌려줌
        messages = [SystemMessage(content=SYSTEM_PROMPT)] + state["messages"]   # 규칙 + 대화
        response = llm.invoke(messages)                                         # response가 AIMessage
        return {"messages": [response]}                                         # 실제 반환값은 dict
    


    # TODO(Q4): 마지막 AI 응답에 tool_calls가 있으면 tools, 없으면 END를 선택한다.
    def route(state: MessagesState) -> str:
        last_message = state["messages"][-1]                                 # 마지막 메시지 가져오기
        if isinstance(last_message, AIMessage) and last_message.tool_calls:  # 마지막 메시지가 AIMessage이고 tool_calls가 있으면
            return "tools"                                                   # 도구 호출로 이동
        else:
            return END                                                       # 그렇지 않으면 종료



    # TODO(Q4): START → 모델, 모델 → 도구 또는 END, 도구 → 모델을 연결하고 컴파일한다.
    # raise NotImplementedError("agent.py의 LangGraph TODO를 작성하세요.")

    graph = StateGraph(MessagesState)                                # 빈 흐름도
    graph.add_node("model", call_model)                              # 모델 칸
    graph.add_node("tools", ToolNode(tool_list))                     # 1. 도구 실행 칸
    graph.add_edge(START, "model")                                   # 2. 시작 → 모델
    graph.add_conditional_edges("model", route, ["tools", END])      # 도구 또는 끝
    graph.add_edge("tools", "model")                                 # 3. 도구 결과 → 다시 모델
    return graph.compile()                                           # 4. 실행할 수 있게 완성
