# Concorrência e isolamento

O executor não possui lock global; operações independentes podem compartilhar o event loop. A proteção contra reexecução usa identidade e resultado persistido. A coordenação distribuída completa depende da integração futura dos nós.
