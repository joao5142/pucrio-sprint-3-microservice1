from sqlalchemy import Column, String, Integer, DateTime, ForeignKey, Float , Enum as SqlEnum
from datetime import datetime
from typing import Union

from  models import Base
from enums.assinatura_enums import AssinaturaCiclo, AssinaturaStatus

class Assinatura(Base):

    __tablename__ = 'assinaturas'

    id = Column(Integer, primary_key=True)
    preco = Column(Float)
    ciclo = Column(SqlEnum(AssinaturaCiclo), nullable=True)
    usuario_id = Column(Integer,  nullable=False)
    status = Column(SqlEnum(AssinaturaStatus), nullable=True)
    criado_em = Column(DateTime, default=datetime.now())
    atualizado_em = Column(DateTime, default=datetime.now(), onupdate=datetime.now())
    deletado_em = Column(DateTime, nullable=True)


    def __init__(self, preco:float, ciclo:AssinaturaCiclo, usuario_id:int, status:AssinaturaStatus):
        self.preco = preco
        self.ciclo = ciclo
        self.usuario_id = usuario_id
        self.status = status


    def to_dict(self):
        return{
            "id": self.id,
            "preco": self.preco,
            "ciclo": self.ciclo.value,
            "usuario_id": self.usuario_id,
            "status": self.status.value,
            "criado_em": self.criado_em,
            "atualizado_em": self.atualizado_em,
            "deletado_em": self.deletado_em,
        }

    def __repr__(self):
        return f"Assinatura(id={self.id}, preco={self.preco}, ciclo={self.ciclo.value}, usuario_id={self.usuario_id}, status={self.status.value})"
