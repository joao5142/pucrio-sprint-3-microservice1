from pydantic import BaseModel
from typing import Optional, List
from models.assinatura import Assinatura


class AssinaturaSchema(BaseModel):
    """ Define como uma nova assinatura a ser inserido deve ser representado
    """
    valor: float 
    ciclo: str 
    usuario_id: str 
    status: str = "PENDENTE"


class AssinaturaStatusSchema(BaseModel):
    """ Define como uma assinatura será atualizada: status.
    """
    status: str 
class AssinaturaQuery(BaseModel):
    """ Define como os parâmetros de consulta para a busca de assinaturas devem ser representados.
    """
    usuario_id: Optional[str] = None
    status: Optional[str] = None
    ciclo: Optional[str] = None

class ViewAssinaturaSchema(BaseModel):
    """ Define como uma assinatura será retornado: assinatura.
    """
    id: int 
    valor: float
    ciclo: str 
    usuario_id: int
    status: str


class ListarAssinaturasSchema(BaseModel):
    """ Define como uma listagem de assinaturas será retornada.
    """
    assinaturas:List[ViewAssinaturaSchema]


class AssinaturaBuscaPorNomeSchema(BaseModel):
    """ Define como deve ser a estrutura que representa a busca. Que será
        feita apenas com base no nome da assinatura.
    """
    termo: str = "Camiseta"


class AssinaturaBuscaPorIDSchema(BaseModel):
    """ Define como deve ser a estrutura que representa a busca. Que será
        feita apenas com base no ID da assinatura.
    """
    id: int 


class ListagemAssinaturasSchema(BaseModel):
    """ Define como uma listagem de assinaturas será retornada.
    """
    assinaturas:List[ViewAssinaturaSchema]


class AssinaturaPath(BaseModel):
    """ Define como deve ser a estrutura que representa o path.
    """
    id: str

class DeletarAssinaturaSchema(BaseModel):
    """ Define como deve ser a estrutura do dado retornado após uma requisição
        de remoção.
    """
    mesage: str
    id: int


def mostrar_assinatura(assinatura: Assinatura):
    """ Retorna uma representação da assinatura seguindo o schema definido em
        ViewAssinaturaSchema.   
    """
    return {
        "id": assinatura.id,
        "valor": assinatura.valor,
        "ciclo": assinatura.ciclo.value,
        "usuario_id": assinatura.usuario_id,
        "status": assinatura.status.value,
    }

def mostrar_assinatura_com_usuario(assinatura: Assinatura):
    """ Retorna uma representação da assinatura seguindo o schema definido em
        ViewAssinaturaSchema.   
    """
    return {
        "id": assinatura.id,
        "valor": assinatura.valor,
        "ciclo": assinatura.ciclo.value,
        "usuario": assinatura.usuario,
        "status": assinatura.status.value,
    }

def mostrar_assinaturas(assinaturas: List[Assinatura]):
    """ Retorna uma representação da assinatura seguindo o schema definido em
        ListarAssinaturasSchema.
    """
    result = []
    for assinatura in assinaturas:
        result.append({
            "id": assinatura.id,
            "valor": assinatura.valor,
            "ciclo": assinatura.ciclo.value,
            "usuario_id": assinatura.usuario_id,
            "status": assinatura.status.value,
        })

    return {"assinaturas": result}