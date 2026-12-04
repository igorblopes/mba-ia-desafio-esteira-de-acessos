# Auditoria e rastreabilidade

Cada ferramenta chamada pelo servidor registra timestamp, nome e argumentos em var/diretorio-consultas.log. A execução real do Passo 9 produziu registros para listar_times, consultar_time, listar_cargos e consultar_colaborador.

O cliente não fabrica registros nem usa o log como fonte de dados. Auditoria de negócio persistente permanece no repositório do Passo 7.
