from flask_openapi3 import OpenAPI, Info, Tag, APIBlueprint
from flask import redirect
from routes.assinatura import assinatura_bp

init_bp = APIBlueprint('init', __name__)

# definindo tags

home_tag = Tag(name="Documentação", description="Seleção de documentação: Swagger, Redoc ou RapiDoc")

@init_bp.get('/', tags=[home_tag])
def home():
    """Redireciona para /openapi, tela que permite a escolha do estilo de documentação.
    """
    return redirect('/openapi')


@init_bp.get('/health', tags=[home_tag])
def health():
    """Retorna a saúde do microservice.
    """
    return {"status": "healthy"}
