# Espera estabilizada

O ADK encerra a emissão de eventos após `RequestInput`; o adaptador persiste o checkpoint antes de devolver o resultado ao chamador. A estabilização foi comprovada na prova controlada pela presença do interrupt persistido e pela retomada posterior.

A resposta HTTP 201 com não sensíveis presentes e sensíveis ausentes não foi comprovada no endpoint padrão, pois seu executor não está configurado.
