from flask_restful import Api, request, Resource
from .serializer import RegistrarUsuarioSerializer, HabilitarUsuarioSerializer, LoginSerializer, PatchUserSerializer
from .model import UsuarioModel
from marshmallow.exceptions import ValidationError
from bcrypt import gensalt, hashpw, checkpw
from bd import conexion
from utils import enviarCorreo, enviarCorreoDeValidacion
from cryptography.fernet import Fernet, InvalidToken
from os import environ
from ast import literal_eval
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from cloudinary import api

class RegistrarUsuario(Resource):
    serializer = RegistrarUsuarioSerializer()

    def post(self):
        data = request.get_json()
        try:
            dataSerializada = self.serializer.load(data)
            salt = gensalt()
            password = dataSerializada.get('password')
            passwordByes = password.encode('utf-8')
            passwordHashed = hashpw(passwordByes, salt).decode('utf-8')

            dataSerializada['password']=passwordHashed

            nuevoUsuario = UsuarioModel(**dataSerializada)
            conexion.session.add(nuevoUsuario)
            conexion.session.commit()

            encriptador = Fernet(environ.get('FERNET_KEY'))
            informacion = {
                "id": nuevoUsuario.id
            }
            
            token = encriptador.encrypt(
                str(informacion).encode('utf-8')).decode('utf-8')
            
            enviarCorreoDeValidacion(nuevoUsuario.correo, token)

            resultado = self.serializer.dump(nuevoUsuario)

            print(passwordHashed)
            return{
                'message': 'Usuario registrado con exito',
                'content' : resultado
            },201

        except ValidationError as error:
            return{
                'message': 'Error al crear usuario',
                'content': error.args
            },400
        
class HabilitarUsuario(Resource):
    serializer = HabilitarUsuarioSerializer()
    def post(self):
        data = request.get_json()
        try:
            dataValidada = self.serializer.load(data)
            token = dataValidada.get('token')

            encriptador = Fernet(environ.get('FERNET_KEY'))
            informacionSecreta = encriptador.decrypt(token).decode('utf-8')
            informacionSecretaDict = literal_eval(informacionSecreta)
            id = informacionSecretaDict.get('id')
            #validado = conexion.session.query(UsuarioModel).filter(UsuarioModel.id == id).with_entities(UsuarioModel.validado).first()
            UsuarioEncontrado = conexion.session.query(UsuarioModel).filter(UsuarioModel.id == id).first()

            if not UsuarioEncontrado:
                return {
                    'message': 'Usuario no existe'
                },400
            if UsuarioEncontrado.validado:
                return {
                    'message': 'El usuario ya esta validado'
                },400
            conexion.session.query(UsuarioModel).filter(
                UsuarioModel.id == id).update({'validado': True})
            conexion.session.commit()

            return {
                'message':'Usuario habilitado exitosamente'
            }
        except ValidationError as error:
            return {
                'message':'Error al obtener token',
                'content': error.args
            },400
        except InvalidToken as error:
            return {
                'message':'Error al obtener data del token',
                'content': error.args
            },400

class Login(Resource):
    serializer = LoginSerializer()
    def post(self):
        data = request.get_json()
        try:
            dataSerializada = self.serializer.load(data)
            usuarioEncontrado = conexion.session.query(UsuarioModel).filter(
                UsuarioModel.correo == dataSerializada.get('correo'), UsuarioModel.validado == True).first()
            if not usuarioEncontrado:
                return {
                    'message': 'Usuario no existe'
                },400
            password = dataSerializada.get('password').encode('utf-8')
            passwordHasheada = usuarioEncontrado.password.encode('utf-8')
            resultado = checkpw(password, passwordHasheada)
            if resultado:
                informacionAdicional = {
                    'nombre': usuarioEncontrado.nombre, 'correo': usuarioEncontrado.correo
                }
                token = create_access_token(
                    identity=str(usuarioEncontrado.id), additional_claims=informacionAdicional)
                return {
                    'message':'Bienvenido',
                    'content': token
                }
            else:
                return {
                    'message': 'Credenciales incorrectas'
                },400
        except ValidationError as error:
            return {
                'message': 'error al login',
                'content': error.args
            },400
        
class Perfil(Resource):
    serializador = RegistrarUsuarioSerializer()
    @jwt_required()
    def get(self):
        identificador = get_jwt_identity()
        print(identificador)
        PerfilEncontrado = conexion.session.query(
            UsuarioModel).filter(UsuarioModel.id == identificador).first()
        resultado = self.serializador.dump(PerfilEncontrado)

        return {
            'message': 'Usuario:',
            'content': resultado
        }
    
    @jwt_required()
    def patch(self):
        serializador = PatchUserSerializer()
        identificador = get_jwt_identity()
        body = request.get_json()
        try:
            UsuarioEncontrada = conexion.session.query(UsuarioModel).filter(
                UsuarioModel.id == identificador).first()

            if not UsuarioEncontrada:
                return {
                    'message' : 'Usuario no existe'
                }, 404

            nuevaInfo = {}
            dataValidada = serializador.load(body)

            if dataValidada.get('nombre'):
                nuevaInfo['nombre'] = dataValidada.get('nombre')

            if dataValidada.get('password'):
                salt = gensalt()
                nuevaPassword = dataValidada.get('password').encode('utf-8')
                passwordHashed = hashpw(nuevaPassword,salt).decode('utf-8')
                nuevaInfo['password'] = passwordHashed

            conexion.session.query(UsuarioModel).filter(
                UsuarioModel.id == identificador).update(nuevaInfo)
            conexion.session.commit()
            
            usuarioActualizada = conexion.session.query(
                UsuarioModel).get(identificador)
            
            conexion.session.commit()

            resultado = self.serializador.dump(usuarioActualizada)
            return {
                'message': 'Usuario actualizada',
                'content': resultado
            }
        except ValidationError as error:
            return{
                'message' : 'Error al actualizar',
                'content' : error.args
            },400

class GenerarLinkImage(Resource):
    def post(self):
        pass