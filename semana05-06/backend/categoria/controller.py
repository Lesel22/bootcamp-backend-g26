from flask_restful import Resource, Api, request
from flask import Blueprint
from .model import CategoriaModel
from bd import conexion
from .serializer import CategoriaSerializer, ReordenarCategoriaSerializer
from marshmallow.exceptions import ValidationError
from datetime import datetime

categorias_blueprint = Blueprint('categorias_bp', __name__)

categoria_api = Api(categorias_blueprint)

class Categorias(Resource):
    serializador = CategoriaSerializer()
    def get(self):
        categorias = conexion.session.query(CategoriaModel).filter(
            CategoriaModel.deletedAt == None).order_by(CategoriaModel.posicion.asc()).all()
        print(categorias)
        resultado = self.serializador.dump(categorias, many=True)
        return {
            'message' : 'Las categorias son',
            'content' : resultado
        }
    
    def post(self):
        body = request.get_json()
        try:
            dataSerializada = self.serializador.load(body)
            ultimaPosicion = conexion.session.query(CategoriaModel).order_by(
                CategoriaModel.posicion.desc()).with_entities(CategoriaModel.posicion).first()
            posicion = ultimaPosicion[0] + 1 if ultimaPosicion and len(
                ultimaPosicion) == 1 else 1
            dataSerializada['posicion'] = posicion
            nuevaCategoria = CategoriaModel(**dataSerializada)
            conexion.session.add(nuevaCategoria)
            conexion.session.commit()
            resultado = self.serializador.dump(nuevaCategoria)
            return {
                'message' : 'Categoria creada',
                'content' : resultado
            }
        except ValidationError as error:
            return {
                'message' : 'Error al crear categoria',
                'content' : error.args
            }
        

class Categoria(Resource):
    serializer = CategoriaSerializer()
    def get(self,id):
        categoriaEncontrada = conexion.session.query(CategoriaModel).filter(
            CategoriaModel.id == id).all()
        if not categoriaEncontrada:
            return {
                'message': 'La categoria existe'
            },404
        resultado = self.serializer.dump(categoriaEncontrada)

        return{
            'content': resultado
        }
    
    def delete(self, id):

        categoriaEncontrada = conexion.session.query(CategoriaModel).filter(
            CategoriaModel.id == id, CategoriaModel.deletedAt == None).with_entities(CategoriaModel.id).first()
        print(categoriaEncontrada)

        if categoriaEncontrada is None:
            return {
                'message' : 'Categoria no existe'
            }, 404
        
        #'deletedAt': datetime.now()
        resultado = conexion.session.query(CategoriaModel).filter(CategoriaModel.id == id).update(
            {CategoriaModel.deletedAt: datetime.now()})
        print(resultado)
        conexion.session.commit()

        return {
            'message': 'Categoria eliminada con exito'
        }
    
    def put(self,id):
        body = request.get_json()
        try:
            categoriaEncontrada = conexion.session.query(CategoriaModel).filter(
                CategoriaModel.deletedAt == None).with_entities(CategoriaModel.id).first()
            
            if not categoriaEncontrada:
                return {
                    'message' : 'Categoria no encontrada'
                }, 404

            dataValidada = self.serializer.load(body)

            conexion.session.query(CategoriaModel).filter(
                CategoriaModel.id == id).update(dataValidada)
            
            categoriaActualizada = conexion.session.query(
                CategoriaModel).get(id)
            
            conexion.session.commit()

            resultado = self.serializer.dump(categoriaActualizada)
            return {
                'message': 'Categoria actualizada',
                'content': resultado
            }
        except ValidationError as error:
            return{
                'message' : 'Error al actualizar',
                'content' : error.args
            },400
        
class ReordenarCategoria(Resource):
    def post(self):
        data = request.get_json()
        serializer = ReordenarCategoriaSerializer()
        try:
            dataSerializada = serializer.load(data)
            categoriaId = dataSerializada.get('categoriaId')
            idVecinoAnterior = dataSerializada.get('idVecinoAnterior')
            idVecinoProximo = dataSerializada.get('idVecinoProximo')

            nuevaPosicion = 0
            # Si hay vecinoAnterior y vecinoProximo entonces se debe acomodar entre esos dos
            if idVecinoAnterior and idVecinoProximo:
                vecinoAnterior = conexion.session.query(
                    CategoriaModel).filter(CategoriaModel.id == idVecinoAnterior).first()
                vecinoProximo = conexion.session.query(
                    CategoriaModel).filter(CategoriaModel.id == idVecinoProximo).first()

                posicionVecinoAnterior = vecinoAnterior.posicion
                posicionVecinoProximo = vecinoProximo.posicion

                nuevaPosicion = (posicionVecinoAnterior +
                                 posicionVecinoProximo)/2
            # Si solo hay vecinoAnterior entonces va al final de la lista
            elif idVecinoAnterior:
                vecinoAnterior = conexion.session.query(
                    CategoriaModel).filter(CategoriaModel.id == idVecinoAnterior).first()
                posicionVecinoAnterior = vecinoAnterior.posicion
                nuevaPosicion = posicionVecinoAnterior + 1
            # Si solo hay vecinoProximo entonces va al inicio de la lista
            elif idVecinoProximo:
                vecinoProximo = conexion.session.query(
                    CategoriaModel).filter(CategoriaModel.id == idVecinoProximo).first()
                posicionVecinoProximo = vecinoProximo.posicion
                nuevaPosicion = posicionVecinoProximo / 2

            conexion.session.query(CategoriaModel).filter(
                CategoriaModel.id == categoriaId).update({'posicion': nuevaPosicion})

            conexion.session.commit()

            return {
                'message': 'Categoria actualizada exitosamente'
            }
        except ValidationError as error:
            return {
                'message': 'Error al cambiar el orden',
                'content' : error.args
            }, 400


categoria_api.add_resource(Categorias, '/categorias')
categoria_api.add_resource(Categoria, '/categoria/<int:id>')
categoria_api.add_resource(ReordenarCategoria, '/categoria/cambiar-orden')