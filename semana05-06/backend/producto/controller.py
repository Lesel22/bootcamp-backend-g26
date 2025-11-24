from flask_restful import Api, request, Resource
from flask import Blueprint
from .model import ProductoModel
from categoria import CategoriaModel
from bd import conexion
from .serializer import ProductoSerializer
from marshmallow.exceptions import ValidationError

producto_blueprint = Blueprint('producto_bp', __name__)

producto_api = Api(producto_blueprint)

class Productos(Resource):
    serializador = ProductoSerializer()
    def get(self):
        status = request.args.get('status')
        filtro = {}
        if status is None:
            filtro = {"disponible" : True}
        elif status == 'all':
            pass
        elif status == 'activos':
            filtro = {"disponible" : True}
        elif status == 'inactivos':
            filtro = {"disponible" : False}
            
        #productos = conexion.session.query(ProductoModel).filter(ProductoModel.disponible == True).all()
        productos = conexion.session.query(ProductoModel).filter_by(**filtro).all()
        resultado = self.serializador.dump(productos, many=True)
        return {
            'message' : 'Los productos son',
            'content' : resultado
        }

    def post(self):
        body = request.get_json()
        try:
            dataSerializada = self.serializador.load(body)
            categoriaId = dataSerializada.get('categoriaId')
            if categoriaId:
                categoriaEncontrada = conexion.session.query(CategoriaModel).filter(
                    CategoriaModel.id == categoriaId).with_entities(CategoriaModel.id).first()
                if categoriaEncontrada is None:
                    return {
                        'message': 'La categoria no existe'
                    },400
            nuevoProducto = ProductoModel(**dataSerializada)
            conexion.session.add(nuevoProducto)
            conexion.session.commit()
            resultado = self.serializador.dump(nuevoProducto)
            return {
                'message' : 'Producto creado',
                'content' : resultado
            }, 201
        except ValidationError as error:
            return {
                'message' : 'Error al crear producto',
                'content' : error.args
            }, 400

class Producto(Resource):
    serializador = ProductoSerializer()

    def get(self,id):
        productoEncontrado = conexion.session.query(
            ProductoModel).filter(ProductoModel.id == id).first()
        if not productoEncontrado:
            return {
                'message': 'Producto no encontrado'
            }, 404
        resultado = self.serializador.dump(productoEncontrado)

        return {
            'content': resultado
        }

producto_api.add_resource(Productos, '/productos')
producto_api.add_resource(Producto, '/producto/<int:id>')