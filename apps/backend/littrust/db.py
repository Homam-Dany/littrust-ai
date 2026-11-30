from sqlalchemy import create_engine, event
from sqlalchemy.engine import URL
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import sessionmaker

from .models import Installation


class Database:
    def __init__(self, url: URL) -> None:
        self.engine = create_engine(url, pool_pre_ping=True, hide_parameters=True)
        if url.get_backend_name() == "sqlite":
            event.listen(self.engine, "connect", self._sqlite_foreign_keys)
        self.sessions = sessionmaker(self.engine, expire_on_commit=False)

    @staticmethod
    def _sqlite_foreign_keys(connection, _record) -> None:
        cursor = connection.cursor()
        cursor.execute("PRAGMA foreign_keys = ON")
        cursor.close()

    def bind_mode(self, mode: str) -> None:
        with self.sessions() as session:
            installation = session.get(Installation, 1)
            if installation is None:
                session.add(Installation(id=1, mode=mode))
                try:
                    session.commit()
                except IntegrityError:
                    session.rollback()
                installation = session.get(Installation, 1)
            if installation is None or installation.mode != mode:
                raise RuntimeError("Cette base appartient à un autre mode LitTrust.")
