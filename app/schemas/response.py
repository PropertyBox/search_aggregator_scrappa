
# from typing import Literal

# from pydantic import BaseModel, Field

# from app.schemas.common import SourceName
# from app.schemas.property import Property
# from app.schemas.video import Video


# class SearchData(BaseModel):

#     # Property listings from four platforms
#     properties: list[Property] = Field(default_factory=list)

#     # YouTube videos
#     videos: list[Video] = Field(default_factory=list)


# class SourceResult(BaseModel):

#     status: Literal[
#         "success",
#         "failed",
#         "partial",
#         "skipped",
#     ]

#     count: int = 0

#     error: str | None = None


# class SearchMeta(BaseModel):

#     # Global property pagination
#     page: int
#     limit: int

#     total_properties: int
#     total_pages: int

#     has_next: bool
#     has_previous: bool

#     # Video information
#     total_videos: int

#     # Freshness configuration
#     max_data_age_days: int


# class SearchResponse(BaseModel):

#     success: bool = True

#     message: str = "Search completed"

#     data: SearchData

#     sources: dict[SourceName, SourceResult]

#     meta: SearchMeta
