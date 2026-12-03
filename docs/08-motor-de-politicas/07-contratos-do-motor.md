# Contratos do motor

Entrada: PedidoAdmissaoValidado, pedido_id e, opcionalmente, hash da política.

Saída: PlanoAcessos com colaborador, recursos não sensíveis, recursos sensíveis e hash da política.

PolicyLoader é responsável por leitura e estrutura. PolicyEngine é responsável somente por composição. Persistência usa PlanoSqliteRepository. Nenhum componente recebe texto livre, saída bruta de agente, lista de acessos ou aprovação.
