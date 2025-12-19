from enum import Enum

class AssinaturaCiclo(Enum):
    MENSAL = 'mensal'
    ANUAL = 'anual'
    SEMESTRAL = 'semestral'
    TRIMESTRAL = 'trimestral'

class AssinaturaStatus(Enum):
    ATIVA = 'ativa'
    CANCELADA = 'cancelada'