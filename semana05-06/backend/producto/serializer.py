from marshmallow_sqlalchemy import SQLAlchemyAutoSchema, fields
from categoria.serializer import CategoriaSerializer
from .model import ProductoModel

class ProductoSerializer(SQLAlchemyAutoSchema):
    categoria = fields.Nested(nested=CategoriaSerializer, dump_only=True)
    class Meta:
        model = ProductoModel
        include_fk = True
        #include_relationships = True