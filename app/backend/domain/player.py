from dataclasses import dataclass


@dataclass(slots=True)
class Player:
    player_id: str
    tag_line: str
    note: str
    tier: str | None
    rank: str | None
    points: int | None

    @classmethod
    def from_db_row(cls, row):
        return cls(
            player_id=row["player_id"],
            tag_line=row["tag_line"],
            note=row["note"],
            tier=row["tier"],
            rank=row["rank"],
            points=row["points"],
        )

    def to_dict(self):
        return {
            "player_id": self.player_id,
            "tag_line": self.tag_line,
            "note": self.note,
            "tier": self.tier,
            "rank": self.rank,
            "points": self.points,
        }

    def display_name(self):
        return f"{self.player_id}#{self.tag_line}"
