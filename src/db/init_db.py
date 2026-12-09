from src.db import models  # noqa: F401
from src.db.database import Base, engine


def init() -> None:
    Base.metadata.create_all(engine)


if __name__ == "__main__":
    init()
    print("tabelas criadas")