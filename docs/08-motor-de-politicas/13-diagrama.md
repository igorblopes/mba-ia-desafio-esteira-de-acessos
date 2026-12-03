# Diagrama do motor

    PedidoAdmissaoValidado
             |
       PolicyLoader
             |
       PoliticaAcessos
       /      |       \
    todos  por_time  por_nivel
       \      |       /
        união de recursos
                |
          deduplicação
                |
      classificação sensível
          /             \
  não sensíveis       sensíveis
          \             /
          PlanoAcessos

O bloco sensiveis participa somente da classificação e nunca da seleção de recursos.
