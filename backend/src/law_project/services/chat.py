"""
질문에 대한 답변을 만드는곳.
router는 HTTP( 주소, 토큰, 상태 코드만) 맡고, 실제 답변을 만드는 일은 여기서 진행.
지금은 stub, 나중에는 이 함수 안 만 agent호출로 바꾸기.
"""

from law_project.schemas.chat import ChatResponse, Turn

def create_answer(domain:str, messages:list[Turn]) -> ChatResponse:
    """
    도메인과 대화기록을 받아 답변과 출처를 돌려줌.
    """
    question = messages[-1].content # 마지막 메세지 = 지금한 질문
    return ChatResponse(
        answer = f"(stub) '{question}'에 대한 답변은 agent 연결 후 제공.",
        citations =[],    
    )