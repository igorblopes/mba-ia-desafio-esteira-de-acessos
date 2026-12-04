# Auditoria do desligamento

O workflow de desligamento pode registrar operações de revogação pelo mesmo
executor resiliente. A ausência confirmada deve ser representada por resultado
semântico `removido` ou `ja_ausente`, sem converter plano previsto em efeito.
