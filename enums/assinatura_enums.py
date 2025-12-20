from enum import Enum

class AssinaturaCiclo(Enum):
    MENSAL = 'MENSAL'
    ANUAL = 'ANUAL'
    SEMESTRAL = 'SEMESTRAL'
    TRIMESTRAL = 'TRIMESTRAL'

class AssinaturaStatus(Enum):
    ATIVA = 'ATIVA'
    PENDENTE = 'PENDENTE'
    CANCELADA = 'CANCELADA'
