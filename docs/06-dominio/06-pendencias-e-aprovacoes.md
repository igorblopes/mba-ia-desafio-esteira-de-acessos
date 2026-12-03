# Pendências e aprovações

As pendências são discriminadas em PendenciaDadoFaltante e PendenciaAprovacao. A segunda exige gestor e recursos sensíveis. Ambas pertencem a um pedido e possuem estado aguardando_resposta ou consumida.

RespostaInformacao contém texto; RespostaAprovacao contém booleano estrito. DecisaoGestor mantém pedido, pendência, gestor e identidade do conjunto sensível. Recusa é decisão válida, não falha técnica.

O consumo em memória é protegido pelo modelo; consumo atômico durável é contrato do Passo 7.
