
from models import Session, Assinatura
from dtos.assinatura import AssinaturaDTO
from env.load import MICROSERVICE2_URL
import requests
from datetime import datetime, timedelta
from enums.assinatura_enums import AssinaturaStatus
from logger import logger

from exceptions.assinatura.assinatura_exceptions import AssinaturaNaoEncontradaError, AssinaturaCriarCobrancaError, AssinaturaBuscarUsuarioError, AssinaturaJaExistenteParaUsuarioError
class AssinaturaService:
    @staticmethod
    def criar_assinatura(assinatura):
        """
        Cria uma nova assinatura.
        """
        assinatura_existente = AssinaturaService.find_by_usuario_id(assinatura.usuario_id)
        
        if assinatura_existente:
            logger.warning(f"Assinatura com ID do usuário {assinatura.usuario_id} já existe.")
            raise AssinaturaJaExistenteParaUsuarioError("Assinatura já existe")

        session = Session()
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
            raise AssinaturaCriarCobrancaError("Erro ao criar cobrança")

        session.commit()

        return  AssinaturaDTO(
            id=assinatura.id,
            valor=assinatura.valor,
            ciclo=assinatura.ciclo,
            usuario_id=assinatura.usuario_id,
            status=assinatura.status,
            criado_em=assinatura.criado_em.isoformat(),
            atualizado_em=assinatura.atualizado_em.isoformat(),
            deletado_em=assinatura.deletado_em.isoformat() if assinatura.deletado_em else None,
        )
    @staticmethod
    def atualizar_status(assinatura_id: str, status: str):
        """
        Atualiza o status de uma assinatura.
        """
        session = Session()
        assinatura = session.query(Assinatura).filter(Assinatura.id == assinatura_id and Assinatura.deletado_em == None).first()
        
        if status not in [s.value for s in AssinaturaStatus]:
            logger.warning(f"Status inválido: {status}")
            raise AssinaturaNaoEncontradaError("Status inválido")

        if assinatura:
            assinatura.status = status
            session.commit()
            return True
        else:
            raise AssinaturaNaoEncontradaError("Assinatura não encontrada")
    @staticmethod
    def achar_por_id(assinatura_id: str):
        """
        Busca uma assinatura pelo ID.
        """
        session = Session()
        assinatura = session.query(Assinatura).filter(Assinatura.id == assinatura_id and Assinatura.deletado_em == None).first()
        
        if not assinatura:
            logger.warning(f"Assinatura com ID {assinatura_id} não encontrada.")
            raise AssinaturaNaoEncontradaError("Assinatura não encontrada")

        response = requests.get(f'https://fakestoreapi.com/users/{assinatura.usuario_id}')
    
        if response.status_code != 200:
            logger.error(f"Erro ao buscar usuário: {response.status_code} - {response.text}")
            raise AssinaturaBuscarUsuarioError("Erro ao buscar usuário")
    
        user = response.json()

        print(user)

        assinatura.usuario = user
        
        if assinatura:
            return AssinaturaDTO(
                id=assinatura.id,
                valor=assinatura.valor,
                ciclo=assinatura.ciclo,
                usuario_id=assinatura.usuario_id,
                status=assinatura.status,
                criado_em=assinatura.criado_em.isoformat(),
                atualizado_em=assinatura.atualizado_em.isoformat(),
                deletado_em=assinatura.deletado_em.isoformat() if assinatura.deletado_em else None,
                usuario=user,
            )
        else:
           raise AssinaturaNaoEncontradaError("Assinatura não encontrada")  
    @staticmethod
    def achar_todas(query):
        """
        Busca todas as assinaturas.
        """
        query_params = {}
        session = Session()

        if query.usuario_id:
            query_params["usuario_id"] = query.usuario_id
        if query.status:
            query_params["status"] = query.status
        if query.ciclo:
            query_params["ciclo"] = query.ciclo
        
        if not query_params:
            assinaturas = session.query(Assinatura).filter(Assinatura.deletado_em == None).all()
        else:
            assinaturas = session.query(Assinatura).filter_by(**query_params).filter(Assinatura.deletado_em == None).all()

        return  [
            AssinaturaDTO(
                id=assinatura.id,
                valor=assinatura.valor,
                ciclo=assinatura.ciclo,
                usuario_id=assinatura.usuario_id,
                status=assinatura.status,
                criado_em=assinatura.criado_em.isoformat(),
                atualizado_em=assinatura.atualizado_em.isoformat(),
                deletado_em=assinatura.deletado_em.isoformat() if assinatura.deletado_em else None,
            )
            for assinatura in assinaturas
        ]
    @staticmethod
    def deletar_por_id(assinatura_id: str):
        """
        Deleta uma assinatura pelo ID.
        """
        session = Session()
        assinatura = session.query(Assinatura).filter(Assinatura.id == assinatura_id and Assinatura.deletado_em == None).first()
        
        if assinatura:
            assinatura.deletado_em = datetime.utcnow()
            session.commit()
            return  True
        else:  
           raise AssinaturaNaoEncontradaError("Assinatura não encontrada")
    @staticmethod
    def find_by_usuario_id(usuario_id: str):
        """
        Busca assinaturas pelo ID do usuário.
        """
        session = Session()
        assinatura = session.query(Assinatura).filter(Assinatura.usuario_id == usuario_id , Assinatura.deletado_em == None).first()
        
        if not assinatura:
            logger.warning(f"Assinatura com ID do usuário {usuario_id} não encontrada.")
            return None

        return AssinaturaDTO(
                id=assinatura.id,
                valor=assinatura.valor,
                ciclo=assinatura.ciclo,
                usuario_id=assinatura.usuario_id,
                status=assinatura.status,
                criado_em=assinatura.criado_em.isoformat(),
                atualizado_em=assinatura.atualizado_em.isoformat(),
                deletado_em=assinatura.deletado_em.isoformat() if assinatura.deletado_em else None,
            )