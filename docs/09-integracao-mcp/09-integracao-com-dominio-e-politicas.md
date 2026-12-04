# Integração com domínio e política

O adaptador implementa DiretorioGateway e retorna Time, CatalogoCargos, Colaborador e ResultadoConsulta. O PolicyEngine continua independente: recebe PedidoAdmissaoValidado já confirmado e não consulta MCP.

A futura validação poderá combinar consulta de time, catálogo de cargos/níveis e consulta de colaborador antes de chamar o motor de políticas.
