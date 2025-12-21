from flask_openapi3 import OpenAPI, Info, Tag, APIBlueprint
from flask import request, jsonify
from sqlalchemy.exc import IntegrityError

from models import  Assinatura
from schemas import AssinaturaSchema, ViewAssinaturaSchema, AssinaturaStatusSchema, AssinaturaPath, AssinaturaQuery, mostrar_assinaturas, mostrar_assinatura, mostrar_assinatura_com_usuario
from logger import logger
from services.assinatura import AssinaturaService
from exceptions.assinatura.assinatura_exceptions import AssinaturaJaExistenteParaUsuarioError, AssinaturaNaoEncontradaError, AssinaturaBuscarUsuarioError, AssinaturaCriarCobrancaError

assinatura_bp = APIBlueprint('assinatura', __name__)

import uuid

# definindo tags

assinatura_tag = Tag(name="Assinatura", description="Rotas relacionadas à assinatura")

@assinatura_bp.get('/assinaturas', tags=[assinatura_tag], strict_slashes=False)
def get_assinaturas(query: AssinaturaQuery):
    """
    Retorna todas as assinaturas com base nos parâmetros de consulta.
    """
    try:
        assinaturas = AssinaturaService.achar_todas(query)
    except Exception as e:
        logger.error(e)
        error_msg = "Não foi possível buscar assinaturas"
        logger.warning(f"Erro ao buscar assinaturas, {error_msg}")
        return {"message": error_msg}, 400

    if not assinaturas:
        return {"assinaturas": []}, 200
    else:
        logger.info(f"%d assinaturas econtradas" % len(assinaturas))
        return mostrar_assinaturas(assinaturas), 200
    
@assinatura_bp.post('/assinaturas', tags=[assinatura_tag], strict_slashes=False)
def cadastrar_assinatura(body: AssinaturaSchema):
    """
    Cadastra uma nova assinatura.
    """
    print(body)
    assinatura = Assinatura(
        id=str(uuid.uuid4()),
        valor=body.valor,
        ciclo=body.ciclo,
        usuario_id=body.usuario_id,
        status=body.status
    )
    logger.info(f"Adicionando assinatura de valor: '{assinatura.valor}'")
    try:
        assinatura = AssinaturaService.criar_assinatura(assinatura)
        
        logger.info("Adicionado assinatura: %s"% assinatura)

        return mostrar_assinatura(assinatura), 200

    except (IntegrityError, AssinaturaJaExistenteParaUsuarioError) as e:
        # como a duplicidade do usuario_id é a provável razão do IntegrityError
        logger.error(e)
        error_msg = "Assinatura de mesmo usuário  ou id  já salvo na base :/"
        logger.warning(f"Erro ao adicionar assinatura {error_msg}")
        return {"message": error_msg}, 409
    except AssinaturaCriarCobrancaError as e:
        logger.error(e)
        error_msg = "Erro ao criar cobrança"
        logger.warning(f"Erro ao adicionar assinatura, {error_msg}")
        return {"message": error_msg}, 400
    except AssinaturaBuscarUsuarioError as e:
        logger.error(e)
        error_msg = "Erro ao buscar usuário"
        logger.warning(f"Erro ao adicionar assinatura, {error_msg}")
        return {"message": error_msg}, 400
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

    try:
        assinatura = AssinaturaService.achar_por_id(assinatura_id)
    except AssinaturaNaoEncontradaError as e:
        logger.error(e)
        error_msg = "Assinatura não encontrada"
        logger.warning(f"Erro ao buscar assinatura, {error_msg}")
        return {"message": error_msg}, 404
    except Exception as e:
        logger.error(e)
        error_msg = "Não foi possível buscar assinatura"
        logger.warning(f"Erro ao buscar assinatura, {error_msg}")
        return {"message": error_msg}, 400
    
    print(assinatura)


    return mostrar_assinatura_com_usuario(assinatura)

    
@assinatura_bp.delete('/assinaturas/<id>', tags=[assinatura_tag])
def deletar_assinatura(path: AssinaturaPath):
    """
    Deleta uma assinatura pelo ID.
    """
    print(path)
    assinatura_id = path.id

    try:
        assinatura = AssinaturaService.achar_por_id(assinatura_id)
    except AssinaturaNaoEncontradaError as e:
        logger.error(e)
        error_msg = "Assinatura não encontrada"
        logger.warning(f"Erro ao buscar assinatura, {error_msg}")
        return {"message": error_msg}, 404
    except Exception as e:
        logger.error(e)
        error_msg = "Não foi possível buscar assinatura"
        logger.warning(f"Erro ao buscar assinatura, {error_msg}")
        return {"message": error_msg}, 400

    if assinatura:
        deletado = AssinaturaService.deletar_por_id(assinatura_id)

        if deletado:
            return {"message": f"Assinatura com ID {assinatura_id} deletada com sucesso."}, 200
        else:
            error_msg = f"Erro ao deletar assinatura com ID {assinatura_id}."
            logger.warning(error_msg)
            return {"message": error_msg}, 500
    else:
        error_msg = f"Assinatura com ID {assinatura_id} não encontrada."
        logger.warning(error_msg)
        return {"message": error_msg}, 404
    
@assinatura_bp.patch('/assinaturas/<id>/status', tags=[assinatura_tag])
def atualizar_status_assinatura(path: AssinaturaPath, body: AssinaturaStatusSchema):
    """
    Atualiza uma assinatura pelo ID.
    """
    print(path)
    assinatura_id = path.id

    try:
        assinatura = AssinaturaService.achar_por_id(assinatura_id)
  
        assinatura.status = body.status
        
        atualizado = AssinaturaService.atualizar_status(assinatura_id, body.status)

        if atualizado:
            return {"message": f"Assinatura com ID {assinatura_id} atualizada com sucesso."}, 200
        else:
            error_msg = f"Erro ao atualizar status da assinatura com ID {assinatura_id}."
            logger.warning(error_msg)
            return {"message": error_msg}, 500
      
    except AssinaturaNaoEncontradaError as e:
        logger.error(e)
        error_msg = "Assinatura não encontrada"
        logger.warning(f"Erro ao buscar assinatura, {error_msg}")
        return {"message": error_msg}, 404
    except Exception as e:
        logger.error(e)
        error_msg = "Erro ao atualizar status da assinatura. " + str(e)
        logger.warning(f"Erro ao atualizar status da assinatura, {error_msg}")
        return {"message": error_msg}, 400