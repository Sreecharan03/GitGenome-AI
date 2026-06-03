import logging

from fastapi import APIRouter

from app.core.exceptions import FAISSNotReadyError
from app.dependencies import FaissSvc
from app.schemas.search import SearchRequest, SearchResponse

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("", response_model=SearchResponse, summary="Semantic search across portfolio")
async def semantic_search(body: SearchRequest, faiss: FaissSvc):
    """
    Search repositories by natural language query using FAISS vector similarity.
    Returns the top-k most semantically relevant projects.
    """
    if not faiss.is_ready():
        raise FAISSNotReadyError()

    results = faiss.search(query=body.query, top_k=body.top_k)
    return SearchResponse(
        query=body.query,
        total_results=len(results),
        results=results,
    )
