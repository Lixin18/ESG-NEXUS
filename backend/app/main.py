    from fastapi.middleware.cors import CORSMiddleware
    from app.api.organization import router as organization_router
    from app.api.assessment import router as assessment_router
    from app.api.document import router as document_router
    from app.api.analysis import router as analysis_router
    from fastapi import FastAPI

    app = FastAPI(
        title="ESG Nexus API",
        description="Autonomous ESG Intelligence Platform",
        version="1.0.0"
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["http://localhost:5173"
                    , "https://esg-nexus-mvqu.vercel.app"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.include_router(organization_router)
    app.include_router(assessment_router)
    app.include_router(document_router)
    app.include_router(analysis_router)

    @app.get("/")
    def home():
        return {
            "message": "Welcome to ESG Nexus",
            "status": "Running",
            "platform": "ESG Sustainability Intelligence"
        }

    @app.get("/health")
    def health_check():
        return {
            "status": "healthy",
            "service": "ESG Nexus Backend"
        }
