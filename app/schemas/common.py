
from enum import Enum


class ListingType(str, Enum):
    SALE = "sale"
    RENT = "rent"
    PG = "pg"


class PropertyType(str, Enum):
    APARTMENT = "apartment"
    INDEPENDENT_HOUSE = "independent_house"
    VILLA = "villa"
    PLOT = "plot"
    COMMERCIAL = "commercial"


class SourceName(str, Enum):
    ACRES_99 = "99acres"
    MAGICBRICKS = "magicbricks"
    NOBROKER = "nobroker"
    HOUSING = "housing"
    YOUTUBE = "youtube"
    INSTAGRAM = "instagram"
    FACEBOOK = "facebook"
    TELEGRAM = "telegram"
