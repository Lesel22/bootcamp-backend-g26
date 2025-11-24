from flask_restful import Resource, request
from cloudinary import utils, uploader
from datetime import datetime
from os import environ
from .serializer import GenerarLinkSerializer, ActualizarFotoUsuarioSerializer
from .model import MultimediaModel
from ..usuarios import UsuarioModel
from marshmallow import ValidationError
from flask_jwt_extended import jwt_required, get_jwt_identity
from uuid import uuid4
from bd import conexion

class GenerarLinkDeFoto(Resource):
    @jwt_required()
    def post(self):
        id_unico = str(uuid4())
        serializador = GenerarLinkSerializer()
        timestamp = round(datetime.now().timestamp())
        try:
            
            data = request.get_json()
            dataValidada = serializador.load(data)
            publicId = id_unico + '_' + dataValidada.get('fileName')
            parametros={
                'timestamp': timestamp,
                'folder': dataValidada.get('folder'),
                'public_id': publicId
            }

            signature = utils.api_sign_request(
                parametros,environ.get('CLOUDINARY_API_SECRET'))
            apiKey = environ.get('CLOUDINARY_API_KEY')
            cloudName = environ.get('CLOUDINARY_NAME')
            folder = dataValidada.get('folder')
            cloudinaryUrl = 'https://api.cloudinary.com/v1_1'
            return {
                'content':{
                'signature': signature,
                'timestamp': timestamp,
                'apiKey': apiKey,
                'url': f'{cloudinaryUrl}/{cloudName}/image/upload',
                'folder': folder,
                'public_id': publicId
                }
            }

        
        except ValidationError as error:
            return {
                'message': 'Error al generar el link',
                'content' : error.args
            }, 400
        
class ActualizarFotoUsuario(Resource): #revisar si errores con mi metodo patch
    @jwt_required()
    def patch(self):
        usuarioId = get_jwt_identity()
        serializer = ActualizarFotoUsuarioSerializer()
        data = request.get_json()
        data['usuarioId'] = usuarioId
        try:
            dataSerializada = serializer.load(data)
            usuarioId = dataSerializada.get('usuarioId')
            if usuarioId:
                categoriaEncontrada = conexion.session.query(UsuarioModel).filter(
                    UsuarioModel.id == usuarioId).with_entities(UsuarioModel.id).first()
                if categoriaEncontrada is None:
                    return {
                        'message': 'Usuario no existe'
                    },400
                
            #Logica de actualizar si hay, crear sino
            with conexion.session.begin(): # logica rollback?
                MultimediaEncontrado = conexion.session.query(MultimediaModel).filter(
                    MultimediaModel.usuarioId == usuarioId).first()
                if MultimediaEncontrado is None:
                    nuevaFoto = MultimediaModel(**dataSerializada)
                    conexion.session.add(nuevaFoto)
                    conexion.session.commit()
                    resultado = serializer.dump(nuevaFoto)
                    return {
                        'message' : 'Foto subida por primera vez',
                        'content' : resultado
                    }, 201
                else:
                    uploader.destroy(MultimediaEncontrado.folder + '/' + MultimediaEncontrado.fileName,
                            cloud_name=environ.get('CLOUDINARY_NAME'))
                    #Deberia conservar un estado de la foto previa, para ubicarla con facilidad al eliminar
                    nuevaInfo = {}
                    nuevaInfo['fileName'] = dataSerializada.get('fileName')
                    nuevaInfo['contentType'] = dataSerializada.get('contentType')
                    nuevaInfo['extension'] = dataSerializada.get('extension')
                    nuevaInfo['folder'] = dataSerializada.get('folder')
                    conexion.session.query(MultimediaModel).filter(
                        MultimediaModel.usuarioId == usuarioId).update(nuevaInfo)

                    multimediaActualizada = conexion.session.query(MultimediaModel).filter(
                        MultimediaModel.usuarioId == usuarioId).first()
                    conexion.session.commit()
                    resultado = serializer.dump(multimediaActualizada)
                    print(MultimediaEncontrado.folder)
                    #uploader.destroy(MultimediaEncontrado.folder + '/' + MultimediaEncontrado.fileName,
                    #        cloud_name=environ.get('CLOUDINARY_NAME'))
                    
                    print(resultado)
                    return {
                        'message' : 'Foto actualizada',
                        'content' : resultado
                    }, 201
           
        except ValidationError as error:
            return {
                'message': 'Error al actualizar usuario',
                'content' : error.args
            }, 400
        
class DevolverMultimediaUrl(Resource):
    @jwt_required()
    def get(self, nombreImagen):
        parametros = {
            'source': 'pruebas/' + nombreImagen,
            'cloud_name':environ.get('CLOUDINARY_NAME'),
            'resource_type':'image',
            'secure': True,
            'transformation': [{'width':400,'height':400, 'crop':'fill'}]
        }
        resultado = utils.cloudinary_url(**parametros)

        return{
            'url': resultado[0]
        }