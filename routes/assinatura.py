from flask_openapi3 import OpenAPI, Info, Tag, APIBlueprint

assinatura_bp = APIBlueprint('assinatura', __name__)

# definindo tags

assinatura_tag = Tag(name="Assinatura", description="Rotas relacionadas à assinatura")

@assinatura_bp.get('/assinaturas', tags=[assinatura_tag])
def home():

    return {"message": "Bem-vindo à rota de assinaturas"}
    
@assinatura_bp.get('/assinaturas/teste', tags=[assinatura_tag])
def teste():

    return {"status": "teste"}
