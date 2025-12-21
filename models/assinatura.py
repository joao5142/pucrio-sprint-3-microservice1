import uuid
from sqlalchemy import Column, DateTime, Float, Enum as SqlEnum, String
from sqlalchemy.dialects.postgresql import UUID 
from datetime import datetime
from models import Base
from enums.assinatura_enums import AssinaturaCiclo, AssinaturaStatus

class Assinatura(Base):

    __tablename__ = 'assinaturas'

    id = Column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4())
    )

    valor = Column(Float, nullable=False)
    ciclo = Column(SqlEnum(AssinaturaCiclo), nullable=False)

    usuario_id = Column(
        String(36),
        nullable=False
    )

    status = Column(SqlEnum(AssinaturaStatus), nullable=True, default=AssinaturaStatus.PENDENTE)

    criado_em = Column(
        DateTime,
        default=datetime.utcnow,
        nullable=False
    )

    atualizado_em = Column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        nullable=False
    )

    deletado_em = Column(DateTime, nullable=True)

    def __init__(self, id, valor, ciclo, usuario_id, status):
        self.id = id
        self.valor = valor
        self.ciclo = ciclo
        self.usuario_id = usuario_id
        self.status = status

    def to_dict(self):
        return {
            "id": self.id,
            "valor": self.valor,
            "ciclo": self.ciclo,
            "usuario_id": self.usuario_id,
            "status": self.status if self.status else None,
            "criado_em": self.criado_em.isoformat(),
            "atualizado_em": self.atualizado_em.isoformat(),
            "deletado_em": self.deletado_em.isoformat() if self.deletado_em else None,
        }

    def __repr__(self):
        return (
            f"Assinatura(id={self.id}, valor={self.valor}, "
            f"ciclo={self.ciclo}, usuario_id={self.usuario_id}, "
            f"status={self.status if self.status else None})"
        )
