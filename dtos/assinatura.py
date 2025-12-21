from dataclasses import dataclass
from typing import Optional

@dataclass
class AssinaturaDTO:
    id: str
    valor: float
    ciclo: str
    usuario_id: str
    status: Optional[str]
    criado_em: str
    atualizado_em: str
    deletado_em: Optional[str]
    usuario: Optional[object] = None