from marshmallow import Schema, fields, validate
from marshmallow_sqlalchemy import SQLAlchemyAutoSchema, auto_field
from enum import Enum
from .model import MultimediaModel

class AllowedExtensionEnum(Enum):
    jpg = 'jpg'
    jpeg = 'jpeg'
    png = 'png'
    gif = 'gif'


allowedContentEnum = [
    'image/jpg',
    'image/jpeg',
    'image/png',
    'image/gif'
]

class GenerarLinkSerializer(Schema):
    fileName = fields.Str(required=True)
    extension = fields.Enum(enum=AllowedExtensionEnum, required=True)
    contentType = fields.Str(validate=validate.OneOf(allowedContentEnum, error="Valor incorrecto: {choices}"), required=True)
    folder = fields.Str(required=False)

class ActualizarFotoUsuarioSerializer(SQLAlchemyAutoSchema):
    usuarioId = auto_field(required=True)

    class Meta:
        model = MultimediaModel
        include_fk = True
