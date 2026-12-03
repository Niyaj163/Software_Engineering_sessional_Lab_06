from typing import Type, TypeVar, Generic, List, Optional
from app.extensions import db

T = TypeVar('T')

class BaseRepository(Generic[T]):
    """
    Base generic repository encapsulating common CRUD database interactions.
    """
    def __init__(self, model_class: Type[T]):
        self.model_class = model_class

    def get_by_id(self, entity_id: int) -> Optional[T]:
        return db.session.get(self.model_class, entity_id)

    def get_all(self) -> List[T]:
        return self.model_class.query.all()

    def add(self, entity: T) -> T:
        db.session.add(entity)
        db.session.commit()
        return entity

    def update(self, entity: T) -> T:
        db.session.commit()
        return entity

    def delete(self, entity: T) -> bool:
        db.session.delete(entity)
        db.session.commit()
        return True

    def commit(self) -> None:
        db.session.commit()

    def rollback(self) -> None:
        db.session.rollback()
