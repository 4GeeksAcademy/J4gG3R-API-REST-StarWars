"""
This module takes care of starting the API Server, Loading the DB and Adding the endpoints
"""
import os
from flask import Flask, request, jsonify, url_for
from flask_migrate import Migrate
from flask_swagger import swagger
from flask_cors import CORS
from utils import APIException, generate_sitemap
from admin import setup_admin
from models import db, User, Planetas, Personajes, Favoritos
#from models import Person
from sqlalchemy import select

app = Flask(__name__)
app.url_map.strict_slashes = False

db_url = os.getenv("DATABASE_URL")
if db_url is not None:
    app.config['SQLALCHEMY_DATABASE_URI'] = db_url.replace("postgres://", "postgresql://")
else:
    app.config['SQLALCHEMY_DATABASE_URI'] = "sqlite:////tmp/test.db"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

MIGRATE = Migrate(app, db)
db.init_app(app)
CORS(app)
setup_admin(app)

# Handle/serialize errors like a JSON object
@app.errorhandler(APIException)
def handle_invalid_usage(error):
    return jsonify(error.to_dict()), error.status_code

# generate sitemap with all your endpoints
@app.route('/')
def sitemap():
    return generate_sitemap(app)

@app.route('/user', methods=['GET'])
def handle_hello():
    all_users = User.query.all()
    results_user = list(map(lambda user: user.serialize(),all_users))
    
    return jsonify(results_user), 200

@app.route('/planet', methods=['GET'])
def get_planets():
    # all_planets = Planetas.query.all()
    
    all_planets = db.session.execute(select(Planetas)).scalars().all()
    results_planets = list(map(lambda planet: planet.serialize(),all_planets))

    return jsonify(results_planets), 200

@app.route('/planet/<int:planet_id>', methods=['GET'])
def get_planet(planet_id):
    # planet = Planetas.query.filter_by(id=planet_id).first() ==> deprecada
    # planet = Planetas.query.get(planet_id) ==> (deprecada) cuando no es por id, si no por otra cosa, (email, nombre, etc) si no es así, es por filter

    planet = db.session.execute(select(Planetas).where(Planetas.id == planet_id)).scalar_one_or_none()

    # planet = db.session.get(Planetas, planet_id)

    return jsonify(planet.serialize()), 200


@app.route('/personaje', methods=['GET'])
def get_characters():
    # all_characters = Personajes.query.all()

    all_characters = db.session.execute(select(Personajes)).scalars().all()
    results_characters = list(map(lambda character: character.serialize(),all_characters))

    return jsonify(results_characters), 200

@app.route('/personaje/<int:personaje_id>', methods=['GET'])
def get_character(personaje_id):
    # character = Personajes.query.filter_by(id=personaje_id).first() ==> deprecada
    # character = Personajes.query.get(personaje_id) ==> (deprecada) cuando no es por id, si no por otra cosa, (email, nombre, etc) si no es así, es por filter

    character = db.session.execute(select(Personajes).where(Personajes.id == personaje_id)).scalar_one_or_none()

    # character = db.session.get(personajes, personaje_id)

    return jsonify(character.serialize()), 200

@app.route('/personaje', methods=['POST'])
def add_personaje():
    
    body = request.get_json()

    if "name" not in body or "age" not in body or "gender" not in body:
        return jsonify({"msg":"Error: debes enviar los parámetros requeridos"}), 400
    
    if not body.get('name') or not body.get('age') or not body.get('gender'):
        return jsonify({"msg": "Error: los campos no pueden estar vacíos"}), 400

    favorite = Personajes(**body)
    db.session.add(favorite)
    db.session.commit()

    response_body = {
        "msg": "personaje creado"
    }

    return jsonify(response_body), 200

@app.route('/planet', methods=['POST'])
def add_planet():
    
    body = request.get_json()

    if "name" not in body or "climate" not in body or "terrain" not in body:
        return jsonify({"msg":"Error: debes enviar los parámetros requeridos"}), 400
    
    if not body.get('name') or not body.get('climate') or not body.get('terrain'):
        return jsonify({"msg": "Error: los campos no pueden estar vacíos"}), 400

    favorite = Planetas(**body)
    db.session.add(favorite)
    db.session.commit()

    response_body = {
        "msg": "personaje creado"
    }

    return jsonify(response_body), 200

@app.route('/planet/<int:planet_id>', methods=['DELETE'])
def delete_planet(planet_id):

    planet = db.session.execute(select(Planetas).where(Planetas.id == planet_id)).scalar_one_or_none()

    db.session.delete(planet)
    db.session.commit()
    
    response_body = {
        "msg": "se elimino",
    }

    return jsonify(response_body), 200

@app.route('/personaje/<int:personaje_id>', methods=['DELETE'])
def delete_personaje(personaje_id):

    personaje = db.session.execute(select(Personajes).where(Personajes.id == personaje_id)).scalar_one_or_none()

    db.session.delete(personaje)
    db.session.commit()
    
    response_body = {
        "msg": "se elimino",
    }

    return jsonify(response_body), 200

@app.route('/favoritos/planet/<int:planet_id>', methods=['POST'])
def add_favorite_planet(planet_id):
    user_id = 1
    planet = db.session.execute(select(Planetas).where(Planetas.id == planet_id)).scalar_one_or_none()
    if not planet:
        return jsonify({"msg": "Planeta no encontrado"}), 400

    favorite = Favoritos(user_id=user_id, planet_id=planet_id)
    db.session.add(favorite)
    db.session.commit()

    return jsonify({"msg": "planeta agregado a favoritos"}), 200

@app.route('/favoritos/personaje/<int:personaje_id>', methods=['POST'])
def add_favorite_personaje(personaje_id):
    user_id = 1
    personaje = db.session.execute(select(Personajes).where(Personajes.id == personaje_id)).scalar_one_or_none()
    if not personaje:
        return jsonify({"msg": "Personaje no encontrado"}), 400

    favorite = Favoritos(user_id=user_id, character_id=personaje_id)
    db.session.add(favorite)
    db.session.commit()

    return jsonify({"msg": "personaje agregado a favoritos"}), 200

@app.route('/favoritos', methods=['GET'])
def get_favorites():
    user_id = 1
    favoritos = db.session.execute(select(Favoritos).where(Favoritos.user_id == user_id)).scalars().all()

    return jsonify([favo.serialize() for favo in favoritos]), 200

@app.route('/favorite/planet/<int:planet_id>', methods=['DELETE'])
def delete_favorite_planet(planet_id):
    favorito = db.session.execute(
        select(Favoritos).where(Favoritos.planet_id == planet_id)
    ).scalar_one_or_none()

    if not favorito:
        return jsonify({"msg": "Favorito de planeta no encontrado"}), 400

    db.session.delete(favorito)
    db.session.commit()

    return jsonify({"msg": "Favorito de planeta eliminado"}), 200

@app.route('/favorite/personaje/<int:personaje_id>', methods=['DELETE'])
def delete_favorite_personaje(personaje_id):
    favorito = db.session.execute(
        select(Favoritos).where(Favoritos.character_id == personaje_id)
    ).scalar_one_or_none()

    if not favorito:
        return jsonify({"msg": "Favorito de personaje no encontrado"}), 404

    db.session.delete(favorito)
    db.session.commit()

    return jsonify({"msg": "Favorito de personaje eliminado"}), 200

# this only runs if `$ python src/app.py` is executed
if __name__ == '__main__':
    PORT = int(os.environ.get('PORT', 3000))
    app.run(host='0.0.0.0', port=PORT, debug=False)
