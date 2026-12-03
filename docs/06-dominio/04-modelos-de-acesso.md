# Modelos de acesso

RecursoPolitica representa uma definição sem colaborador; RecursoAcesso representa e-mail, time GitHub, canal de chat ou papel de nuvem já aplicado a uma pessoa. A identidade lógica é sistema + colaborador_id + recurso; identificador externo é separado.

PlanoAcessos mantém tuplas imutáveis de recursos sensíveis e não sensíveis. O validador rejeita duplicidade, sobreposição, classificação incoerente e recurso de outro colaborador.

PoliticaAcessos representa os blocos todos, por_time, por_nivel e sensiveis, mas não calcula composição nesta etapa.
