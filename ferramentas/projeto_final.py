"""Projeto final (mundo 18): duas redes, uma comparação honesta, no laboratório Synapse."""
from conteudo import L, nota, tabela

def op(t, p, porque):
    return {"texto": t, "pontos": p, "porque": porque}

PROJETO = {
  "id": "projeto-final", "minimo": 70,
  "titulo": L("Duas redes, uma comparação honesta", "Two networks, one honest comparison"),
  "cenario": L("O laboratório Synapse precisa decidir qual rede vai reconhecer as espécies nas câmeras: uma rede densa simples ou uma CNN pequena. O conjunto tem 4.000 fotos licenciadas, tiradas de 80 vídeos, e a resposta precisa caber numa placa de 32 MB. O comitê pediu o seu relatório. Sete decisões, sem dicas.",
               "The Synapse lab must decide which network will recognise species on the cameras: a simple dense network or a small CNN. The dataset has 4,000 licensed photos, taken from 80 videos, and the answer must fit on a 32 MB board. The committee asked for your report. Seven decisions, no hints."),
  "como": L("Para cada decisão, escolha a opção que você defenderia diante do comitê. No fim, você recebe uma nota de 0 a 100 com o comentário de cada escolha. Aprovação a partir de 70; dá para refazer, e vale a melhor nota.",
            "For each decision, pick the option you would defend before the committee. At the end you get a score from 0 to 100 with feedback on each choice. Pass from 70; you can redo it, and your best score counts."),
  "decisoes": [
    {"tema": L("Divisão dos dados", "Data split"), "enunciado": L("Como dividir as 4.000 fotos em treino, validação e teste?", "How do you split the 4,000 photos into training, validation and test?"), "opcoes": [
      op(L("Sortear foto por foto em 70%, 15% e 15%, que é a divisão mais comum nos tutoriais", "Shuffle photo by photo into 70%, 15% and 15%, the most common split in tutorials"), 4, L("Fotos do mesmo vídeo caem nos dois lados: vazamento.", "Photos from the same video land on both sides: leakage.")),
      op(L("Separar por vídeo inteiro, 56 para treino, 12 para validação e 12 para teste, e guardar o teste fechado", "Split by whole video, 56 for training, 12 for validation and 12 for test, and keep the test sealed"), 15, L("Ótimo: sem vazamento, e o teste só é aberto no fim.", "Great: no leakage, and the test is only opened at the end.")),
      op(L("Usar todas as fotos no treino e conferir a acurácia nelas mesmas, para aproveitar cada exemplo", "Use every photo for training and check accuracy on them too, to make the most of each example"), 0, L("Isso mede memória, não generalização.", "That measures memory, not generalisation."))]},
    {"tema": L("Linha de base", "Baseline"), "enunciado": L("Contra o que as duas redes serão comparadas?", "What will both networks be compared against?"), "opcoes": [
      op(L("Contra o número de 99% que aparece no artigo original da CNN, com outro conjunto de dados", "Against the 99% figure in the CNN's original paper, on another dataset"), 3, L("Outro conjunto, outra tarefa: não é comparável.", "Another dataset, another task: not comparable.")),
      op(L("Contra nada: a rede com maior acurácia no teste vence, e isso já basta para o relatório", "Against nothing: the network with the highest test accuracy wins, and that's enough for the report"), 4, L("Sem linha de base, não se sabe se 80% é bom.", "Without a baseline, you can't tell whether 80% is good.")),
      op(L("Contra chutar sempre a espécie mais comum e contra uma regressão logística simples", "Against always guessing the most common species and against a simple logistic regression"), 12, L("Isso: mostra quanto cada rede realmente acrescenta.", "Yes: it shows how much each network really adds."))]},
    {"tema": L("Treino justo", "Fair training"), "enunciado": L("Como treinar as duas redes para a comparação ser justa?", "How do you train both networks so the comparison is fair?"), "opcoes": [
      op(L("Mesmo orçamento máximo de épocas, mesma regra de parada antecipada, mesma busca de taxa e 5 sementes para as duas", "Same maximum epoch budget, same early stopping rule, same rate search and 5 seeds for both"), 15, L("Ótimo: mesmas condições e variação medida. Cada rede pode parar numa época diferente, desde que a regra seja igual.", "Great: same conditions and the spread measured. Each network may stop at a different epoch, as long as the rule is the same.")),
      op(L("Dar mais épocas à CNN, que é a aposta da equipe, e uma rodada só para a rede densa", "Give the CNN, the team's bet, more epochs and the dense network a single run"), 2, L("Favorece uma das redes: a comparação perde o valor.", "It favours one network: the comparison loses its worth.")),
      op(L("Uma rodada de cada rede com os valores padrão da biblioteca, sem mexer em nada", "One run of each network with the library defaults, touching nothing"), 6, L("Justo, mas uma semente só não mostra o quanto é sorte.", "Fair, but a single seed doesn't show how much is luck."))]},
    {"tema": L("Curvas", "Curves"), "enunciado": L("A CNN tem perda de treino 0,05 e de validação subindo desde a época 30, de 100. O que fazer?", "The CNN has training loss 0.05 and validation loss rising since epoch 30, of 100. What do you do?"),
     "contexto": [nota(L("Rede densa: treino 0,62, validação 0,66, as duas ainda caindo devagar.", "Dense network: training 0.62, validation 0.66, both still falling slowly."), L("Para comparar", "For comparison"))],
     "opcoes": [
      op(L("Nas duas redes: aumento de dados, orçamento máximo maior e a mesma parada antecipada; depois, repetir", "On both networks: data augmentation, a larger maximum budget and the same early stopping; then repeat"), 15, L("Isso: a CNN para quando começa a decorar, a densa, que ainda não chegou ao limite, ganha espaço para treinar, e a regra continua igual para as duas.", "Yes: the CNN stops when it starts memorising, the dense one, which hasn't reached its limit yet, gets room to train, and the rule stays the same for both.")),
      op(L("Aumentar a CNN, porque a perda de treino baixa mostra que ela é a melhor arquitetura", "Make the CNN bigger, because the low training loss shows it's the best architecture"), 2, L("Mais capacidade piora a decoreba.", "More capacity worsens the memorising.")),
      op(L("Parar as duas na época 30, para usar exatamente a mesma regra nas duas redes", "Stop both at epoch 30, to apply exactly the same rule to both networks"), 6, L("Parece justo, mas a época 30 foi escolhida pela curva da CNN e corta a densa antes da hora. Igual tem que ser a regra de parada, não a época.", "It looks fair, but epoch 30 was picked from the CNN's curve and cuts the dense one off too early. The stopping rule must be the same, not the epoch."))]},
    {"tema": L("Resultado", "Result"), "enunciado": L("No teste, o que o relatório mostra?", "On the test, what does the report show?"),
     "contexto": [tabela([L("Modelo", "Model"), L("Acurácia (5 sementes)", "Accuracy (5 seeds)"), L("Câmera noturna", "Night camera")],
       [[L("Mais comum", "Most common"), "41%", "41%"], [L("Rede densa", "Dense network"), "78% ± 1,2", "61%"], [L("CNN pequena", "Small CNN"), "91% ± 0,7", "74%"]])],
     "opcoes": [
      op(L("Só a acurácia geral da CNN, 91%, que é o melhor número da tabela inteira", "Only the CNN's overall accuracy, 91%, the best number in the whole table"), 3, L("Esconde a variação, a linha de base e a câmera noturna.", "It hides the spread, the baseline and the night camera.")),
      op(L("A tabela inteira, com variação, linha de base e o resultado por câmera, destacando a noturna", "The whole table, with spread, baseline and the per-camera result, highlighting the night one"), 15, L("Ótimo: resultado honesto, incluindo onde falha.", "Great: an honest result, including where it fails.")),
      op(L("A melhor semente de cada rede, para mostrar o potencial máximo de cada arquitetura", "Each network's best seed, to show each architecture's maximum potential"), 4, L("Escolher a semente de sorte infla o número.", "Picking the lucky seed inflates the number."))]},
    {"tema": L("Custo", "Cost"), "enunciado": L("A CNN tem 9 milhões de parâmetros em float32. Como ela vai para a placa de 32 MB?", "The CNN has 9 million parameters in float32. How does it get onto the 32 MB board?"), "opcoes": [
      op(L("Do jeito que está: 9 milhões de parâmetros é pouco para uma rede moderna", "As it is: 9 million parameters is little for a modern network"), 3, L("9 milhões × 4 bytes = 36 MB: não cabe.", "9 million × 4 bytes = 36 MB: it doesn't fit.")),
      op(L("Quantizada para int8 (9 MB), medindo de novo a acurácia e a latência na placa", "Quantised to int8 (9 MB), measuring accuracy and latency again on the board"), 13, L("Isso: cabe, e o custo de precisão é medido.", "Yes: it fits, and the precision cost is measured.")),
      op(L("Trocar pela rede densa, que é menor, sem medir mais nada", "Swap in the dense network, which is smaller, without measuring anything else"), 5, L("Abre mão de 13 pontos sem tentar caber a CNN.", "It gives up 13 points without trying to fit the CNN."))]},
    {"tema": L("Limites", "Limits"), "enunciado": L("O que entra na seção de limites do relatório?", "What goes in the report's limits section?"), "opcoes": [
      op(L("Nada: limites enfraquecem o relatório e o comitê quer uma recomendação clara", "Nothing: limits weaken the report and the committee wants a clear recommendation"), 0, L("Esconder limites é o que derruba a confiança depois.", "Hiding limits is what destroys trust later.")),
      op(L("Uma lista genérica de que toda rede neural pode errar e precisa de cuidado no uso", "A generic list saying every neural network can err and needs care in use"), 4, L("Genérico demais para ajudar alguém a decidir.", "Too generic to help anyone decide.")),
      op(L("Câmera noturna com 74%, só 80 vídeos, licença das fotos e o que monitorar depois de instalar", "Night camera at 74%, only 80 videos, the photos' licence and what to monitor after installing"), 15, L("Ótimo: limites concretos, com o que fazer a seguir.", "Great: concrete limits, with what to do next."))]},
  ],
}
assert sum(max(o["pontos"] for o in d["opcoes"]) for d in PROJETO["decisoes"]) == 100

# A melhor opção de cada decisão gira entre as posições, para a resposta não ficar sempre no mesmo lugar.
for _k, _d in enumerate(PROJETO["decisoes"]):
    _ops = _d["opcoes"]
    _melhor = max(_ops, key=lambda o: o["pontos"])
    _resto = [o for o in _ops if o is not _melhor]
    _alvo = (_k + 2) % len(_ops)
    _d["opcoes"] = _resto[:_alvo] + [_melhor] + _resto[_alvo:]
