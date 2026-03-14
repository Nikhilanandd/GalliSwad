import enum


class PriceRange(str, enum.Enum):
    budget = "budget"
    affordable = "affordable"
    premium = "premium"


class SuggestionStatus(str, enum.Enum):
    pending = "pending"
    approved = "approved"
    rejected = "rejected"


class CrowdLevel(str, enum.Enum):
    low = "low"
    busy = "busy"
    peak = "peak"
