from flask_openapi3 import OpenAPI, Info, Tag
from flask import redirect
from urllib.parse import unquote

from sqlalchemy.exc import IntegrityError

from logger import logger
from schemas import *
from flask_cors import CORS
from models import Assinatura

from routes import init_bp, assinatura_bp

info = Info(title="Microservice 1", version="1.0.0")
app = OpenAPI(__name__, info=info)
CORS(app)

# importando rotas

app.register_api(init_bp)
app.register_api(assinatura_bp)
