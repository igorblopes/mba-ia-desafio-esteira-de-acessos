# Modelagem do domínio

Pedido é a raiz do agregado de negócio; plano, pendência e referências de resultados pertencem ao seu ciclo de vida. Colaborador, time e cargo são snapshots confirmados do diretório. Operações e eventos têm identidade própria para sobreviver a retomadas e auditoria.

Objetos de valor: EmailCorporativo, IdentidadeAcesso, IDs tipados por Annotated e ReferenciaExterna. A entidade não persiste nem chama infraestrutura.

Dependências permitidas: biblioteca de validação e serialização. Dependências proibidas no domínio: ADK, rede, banco, ORM, simuladores e HTTP.
