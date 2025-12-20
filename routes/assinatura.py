from flask_openapi3 import OpenAPI, Info, Tag, APIBlueprint
from flask import request, jsonify
from sqlalchemy.exc import IntegrityError
from datetime import datetime, timedelta

import uuid
import requests

from env.load import MICROSERVICE2_URL


from models import Session, Assinatura
from schemas import AssinaturaSchema, ViewAssinaturaSchema, AssinaturaPath, AssinaturaQuery, mostrar_assinaturas, mostrar_assinatura, mostrar_assinatura_com_usuario
from logger import logger

assinatura_bp = APIBlueprint('assinatura', __name__)

# definindo tags

assinatura_tag = Tag(name="Assinatura", description="Rotas relacionadas à assinatura")

@assinatura_bp.get('/assinaturas', tags=[assinatura_tag])
def get_assinaturas(query: AssinaturaQuery):
    """
    Retorna todas as assinaturas com base nos parâmetros de consulta.
    """
    session = Session()
    query_params = {}

    if query.usuario_id:
        query_params["usuario_id"] = query.usuario_id
    if query.status:
        query_params["status"] = query.status
    if query.ciclo:
        query_params["ciclo"] = query.ciclo
    
    if not query_params:
        assinaturas = session.query(Assinatura).all()
    else:
        assinaturas = session.query(Assinatura).filter_by(**query_params).all()

    if not assinaturas:
        return {"assinaturas": []}, 200
    else:
        logger.info(f"%d assinaturas econtradas" % len(assinaturas))
        return mostrar_assinaturas(assinaturas), 200
    
@assinatura_bp.post('/assinaturas', tags=[assinatura_tag])
def cadastrar_assinatura(body: AssinaturaSchema):
    """
    Cadastra uma nova assinatura.
    """
    print(body)
    assinatura = Assinatura(
        valor=body.valor,
        ciclo=body.ciclo,
        usuario_id=body.usuario_id,
        status=body.status
    )
    logger.info(f"Adicionando assinatura de valor: '{assinatura.valor}'")
    try:
        session = Session()
        assinatura.id = str(uuid.uuid4())
        session.add(assinatura)
        
        print(assinatura)

        data_vencimento = datetime.now() + timedelta(days=5)

        cobranca_response = requests.post(MICROSERVICE2_URL + '/cobrancas', json={
            "assinatura_id": assinatura.id,
            "valor": assinatura.valor,
            "data_vencimento": data_vencimento.strftime("%Y-%m-%d") ,
            "descricao": f"Cobrança para assinatura {assinatura.id}"
        })

        if cobranca_response.raise_for_status():
            logger.error(f"Erro ao criar cobrança: {cobranca_response.status_code} - {cobranca_response.text}")
            session.rollback()
            return {"message": "Erro ao criar cobrança"}, 500

        session.commit()
        logger.info("Adicionado assinatura: %s"% assinatura)
        return mostrar_assinatura(assinatura), 200

    except IntegrityError as e:
        # como a duplicidade do nome é a provável razão do IntegrityError
        logger.error(e)
        error_msg = "Assinatura de mesmo preço, ciclo, usuário e status já salvo na base :/"
        logger.warning(f"Erro ao adicionar assinatura '{assinatura.preco}', {error_msg}")
        return {"message": error_msg}, 409

    except Exception as e:
        # caso um erro fora do previsto
        logger.error(e)
        error_msg = "Não foi possível salvar nova assinatura"
        logger.warning(f"Erro ao adicionar assinatura, {error_msg}")
        return {"message": error_msg}, 400


@assinatura_bp.get('/assinaturas/<id>', tags=[assinatura_tag])
def get_assinatura(path: AssinaturaPath):
    """
    Retorna uma assinatura pelo ID.
    """
    print(path)
    assinatura_id = path.id
    session = Session()
    assinatura = session.query(Assinatura).filter(Assinatura.id == assinatura_id).first()
    
    print(assinatura)

    if not assinatura:
        logger.warning(f"Assinatura com ID {assinatura_id} não encontrada.")
        return {"message": f"Assinatura com ID {assinatura_id} não encontrada."}, 404

    response = requests.get(f'https://fakestoreapi.com/users/{assinatura.usuario_id}')
   
    if response.status_code != 200:
        return {
            "message": "Usuário não encontrado no serviço externo"
        }, 502

   
    user = response.json()

    print(user)

    assinatura.usuario = user


    return mostrar_assinatura_com_usuario(assinatura)

    

@assinatura_bp.delete('/assinaturas/<id>', tags=[assinatura_tag])
def deletar_assinatura(path: AssinaturaPath):
    """
    Deleta uma assinatura pelo ID.
    """
    print(path)
    assinatura_id = path.id

    session = Session()
    assinatura = session.query(Assinatura).filter(Assinatura.id == assinatura_id).first()
    if assinatura:
        assinatura.deletado_em = datetime.utcnow()
        session.commit()
        return {"message": f"Assinatura com ID {assinatura_id} deletada com sucesso."}, 200
    else:
        error_msg = f"Assinatura com ID {assinatura_id} não encontrada."
        logger.warning(error_msg)
        return {"message": error_msg}, 404
    