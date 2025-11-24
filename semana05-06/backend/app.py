from flask import Flask, render_template
from bd import conexion
from os import environ
from dotenv import load_dotenv
from categoria import categorias_blueprint, CategoriaModel
from producto import producto_blueprint
from flask_migrate import Migrate
from flask_cors import CORS
load_dotenv()

app = Flask(__name__)

CORS(app,origins=['http://localhost:5173'], methods=['GET','POST','PUT','DELETE'])
#print(app.config)

app.config['SQLALCHEMY_DATABASE_URI'] = environ.get('DATABASE_URL')

conexion.init_app(app)

Migrate(app, conexion)

@app.route('/')
def inicio():
    data = [{"id": 1, "nombre": "Eduardo", "edad": 21},
            {"id": 2, "nombre": "Luis", "edad": 18},
            {"id": 3, "nombre": "Sebastian", "edad": 19}]
    
    categorias = conexion.session.query(CategoriaModel).all()
    print(categorias)
    return render_template('inicio.html', nombre ='Backend-G26', data = data, categorias=categorias)

app.register_blueprint(categorias_blueprint)
app.register_blueprint(producto_blueprint)

if(__name__ == '__main__'):
    app.run(debug=True)