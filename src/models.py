from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import String, Boolean, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import List

db = SQLAlchemy()

class User(db.Model):
    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)
    password: Mapped[str] = mapped_column(nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean(), nullable=False)
    username: Mapped[str] = mapped_column(nullable=False)

    favorites: Mapped[list["Favoritos"]] = relationship("Favoritos", back_populates="user")


    def serialize(self):
        return {
            "id": self.id,
            "email": self.email,
            "username": self.username,
            # do not serialize the password, its a security breach
        }

class Planetas(db.Model):
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)
    climate: Mapped[str] = mapped_column(nullable=False)
    terrain: Mapped[str] = mapped_column(nullable=False)

    favorites = relationship("Favoritos", back_populates="planet")


    def serialize(self):
        return {
            "id": self.id,
            "name": self.name,
            "climate": self.climate,
            "terrain": self.terrain,
            # do not serialize the password, its a security breach
        }
    
class Personajes(db.Model):
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)
    age: Mapped[int] = mapped_column(nullable=False)
    gender: Mapped[bool] = mapped_column(Boolean(), nullable=False)

    favorites = relationship("Favoritos", back_populates="character")

    def serialize(self):
        return {
            "id": self.id,
            "name": self.name,
            "age": self.age,
            "gender": "male" if self.gender else "female",
            # do not serialize the password, its a security breach
        }
    
class Favoritos(db.Model):
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id = mapped_column(ForeignKey('user.id'), nullable=False)
    character_id = mapped_column(ForeignKey('personajes.id'), nullable=True)
    planet_id = mapped_column(ForeignKey('planetas.id'), nullable=True)

    user = relationship("User", back_populates="favorites")
    character = relationship("Personajes", back_populates="favorites")
    planet = relationship("Planetas", back_populates="favorites")

    def serialize(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "character_id": self.character_id if self.character_id else None,
            "planet_id": self.planet_id if self.planet_id else None,
            # do not serialize the password, its a security breach
        }
