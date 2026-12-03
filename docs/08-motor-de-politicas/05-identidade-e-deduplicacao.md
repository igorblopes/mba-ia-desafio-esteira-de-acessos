# Identidade e deduplicação

RecursoPolitica é a definição sem colaborador; RecursoAcesso é o recurso aplicado. A identidade final é sistema + colaborador_id + recurso.

O motor deduplica por sistema e recurso antes de separar conjuntos. Recursos repetidos preservam um único acesso e combinam suas origens. A ordenação canônica torna o resultado independente da ordem de processamento.
