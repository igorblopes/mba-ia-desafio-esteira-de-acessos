# Carregamento e validação

PolicyLoader localiza dados/politica.json a partir da raiz do repositório, lê bytes, calcula SHA-256 e valida blocos, tipos, listas e identificadores. PolicyReadError representa falha de leitura; PolicyStructureError representa JSON ou conteúdo inválido.

O carregamento é explícito e produz LoadedPolicy imutável com política, hash e caminho. Não há hot reload. Um plano pode preservar o hash para rastreabilidade.

O arquivo oficial não foi modificado.
