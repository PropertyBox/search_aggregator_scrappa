
# from datetime import datetime

# from pydantic import BaseModel, Field, HttpUrl

# from app.schemas.common import SourceName


# class Video(BaseModel):

#     # Unique video identity
#     id: str = Field(
#         description="Unique video ID, e.g. youtube:abc123"
#     )

#     source: SourceName = SourceName.YOUTUBE

#     # Video information
#     title: str

#     description: str | None = None

#     # Video links
#     thumbnail_url: HttpUrl | None = None
#     video_url: HttpUrl

#     # Channel information
#     channel_name: str | None = None
#     channel_url: HttpUrl | None = None

#     # Video freshness
#     published_at: datetime
#     fetched_at: datetime
