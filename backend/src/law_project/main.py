from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from law_project.core.config import Settings, get_settings
from law_project.routers import chat

# 이 함수에 설정을 넣어줄수있음. 들어올수있는건 Settings 객체 or None.
# None이면  기본값은 None.  즉 어떤 설정을 쓸지 고르는것.
# 이 함수는 FastAPI 앱을 돌려줌.
def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or get_settings() # 설정을 가져옴

    app = FastAPI(
        title= "German Legal agent API",
        version= "0.1.0",
        description= "An API for a German legal agent that provides legal information and assistance.",
        docs_url= "/docs" if settings.docs_enabled else None, # docs_enabled가 True
        redoc_url= "/redoc" if settings.docs_enabled else None, # docs_enabled가 True
        openapi_url= "/openapi.json" if settings.docs_enabled else None, # docs_enabled가 True
    )
    @app.get("/health", tags=["system"], summary="서버 상태 확인")
    def health():
        return {"status": "ok"}

    # CORS: 브라우저는 다른 주소(포트가 달라도 다른 주소)의 페이지가 이 API를 부를 때
    # 먼저 OPTIONS로 허락을 묻는다. 이 미들웨어가 그 질문에 답하고, 허용한 주소에만 응답 헤더를 붙인다.
    # 브라우저에만 해당하는 규칙이라 curl이나 서버끼리의 호출에는 영향이 없다.
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_methods=["GET", "POST"],
        allow_headers=["Authorization", "Content-Type"],
    )

    app.include_router(chat.router) # chat.py에 있는 router를 FastAPI 앱에 등록
    return app
app = create_app() # FastAPI 앱 생성