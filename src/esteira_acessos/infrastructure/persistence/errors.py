class PersistenceError(RuntimeError):
    """Falha de armazenamento que não é uma regra de negócio."""


class ConcurrencyConflict(PersistenceError):
    """A atualização otimista perdeu a corrida para outra atualização."""


class StorageConfigurationError(PersistenceError):
    """Configuração de armazenamento inválida ou insegura."""
