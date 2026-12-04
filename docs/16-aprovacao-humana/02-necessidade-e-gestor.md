# Necessidade e gestor

`ApprovalService.recursos_sensiveis` apenas lê o plano produzido pela política.
`preparar_via_diretorio` chama `consultar_gestor` do adaptador MCP; não existe
constante para Sofia Arantes nem fallback de autorização quando o diretório
falha.
