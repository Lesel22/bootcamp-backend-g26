from bd import conexion
from sqlalchemy import Column, types

class CategoriaModel(conexion.Model):
    id = Column(type_ =types.Integer, autoincrement=True, nullable=False, primary_key=True)
    nombre = Column(type_ =types.Text, nullable=False)
    posicion = Column(type_ =types.Float, nullable=False)

    deletedAt = Column(type_ = types.DateTime, name = 'deleted_at')

    __tablename__ = 'categorias'