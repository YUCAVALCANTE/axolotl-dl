// Axolotl.dl: textos fixos da interface em PT e EN. tx() lê os textos {pt, en} do conteúdo.
const CHAVE_IDIOMA = 'code-fauna-idioma';
let lang = 'pt';
export const getLang = () => lang;
export function setLang(l, guardar = false) {
  lang = l === 'en' ? 'en' : 'pt';
  document.documentElement.lang = lang === 'en' ? 'en' : 'pt-BR';
  if (guardar) { try { localStorage.setItem(CHAVE_IDIOMA, lang); } catch { /* sem armazenamento */ } }
}
// Idioma: ?lang= na URL, depois o escolhido em qualquer jogo da Code Fauna, depois o do navegador.
export function idiomaInicial() {
  const q = new URLSearchParams(location.search).get('lang');
  if (q === 'en' || q === 'pt') return q;
  try { const g = localStorage.getItem(CHAVE_IDIOMA); if (g === 'en' || g === 'pt') return g; } catch { /* nada */ }
  return /^pt/i.test(navigator.language || 'pt') ? 'pt' : 'en';
}
export const tx = o => o == null ? '' : typeof o === 'string' ? o : (o[lang] ?? o.pt ?? '');
export const L = (pt, en) => lang === 'en' ? en : pt;

const T = {
  pt: {
    titulo: 'Curso de deep learning grátis, jogando · Axolotl.dl',
    voltarCf: 'Voltar para a Code Fauna', ajustes: 'Ajustes', fechar: 'Fechar', idioma: 'Idioma', inicio: 'Início',
    lead: 'No laboratório Synapse, uma rede neural de vidro parou de aprender. Com o Axolotl, você conserta a rede peça por peça: tensores, neurônios, gradientes, convoluções, atenção e transformers, treinando redes de verdade no navegador.',
    comecar: 'Começar a jornada', continuar: 'Continuar', continuarMissao: 'Continuar: {m}', proximaMissao: 'Próxima missão:', primeiraVez: 'A primeira missão leva um minuto.',
    xp: 'XP', nivel: 'Nível', sequencia: 'Dias seguidos', meta: 'Meta da semana', metaDias: '{a} de {b} dias', semMeta: 'Definir meta',
    estante: 'A rede do laboratório', estanteTx: 'Cada mundo é um neurônio de vidro, em quatro camadas. Cada neurônio tem duas missões; o último de cada camada fecha o ato com um desafio. Ao concluir, ele acende.',
    ato: 'Ato {n}', mundo: 'Mundo {n}', missoesDe: '{a} de {b} missões', travado: 'Conclua o mundo {n} para abrir', aberto: 'Aberto', completo: 'Completo',
    gavetas: 'Bancada do laboratório', revisao: 'Revisão', revisaoTx: '{n} cartões para hoje', revisaoNada: 'Nada para hoje', diario: 'Diário de regras', diarioTx: '{n} regras anotadas',
    conquistas: 'Conquistas', conquistasTx: '{a} de {b} contas de vidro', certificado: 'Certificado', certificadoTx: '{a} de {b} missões', jaSei: 'Já sei um pouco', jaSeiTx: 'Teste rápido por ato',
    projeto: 'Projeto final', projetoTx: 'Comparação honesta',
    sumario: 'Sumário', vaiSaber: 'Ao fim deste mundo você sabe', desafioAto: 'Desafio do ato', nova: 'Nova', emAndamento: 'Em andamento', concluida: 'Concluída', pulada: 'Liberada pelo teste',
    jogar: 'Jogar', jogarDeNovo: 'Jogar de novo', retomar: 'Retomar', voltarEstante: 'Voltar à rede',
    passo: 'Passo {a} de {b}', verificar: 'Verificar', seguir: 'Seguir', pedirDica: 'Pedir dica', dicaN: 'Dica {a} de {b}', exemplo: 'Ver o raciocínio', comecarMissao: 'Começar a missão',
    certo: 'Isso!', quase: 'Quase', ainda: 'Ainda não', escolhaUma: 'Escolha uma opção antes de verificar.', escolhaAlgo: 'Marque pelo menos uma opção.', classifiqueTodos: 'Escolha um grupo para cada item.', preenchaTudo: 'Preencha todas as células.', digiteNumero: 'Escreva um número, como 12 ou 12,5.', treineAntes: 'Treine a rede antes de verificar.', treineDeNovo: 'Você mudou um ajuste: treine de novo antes de verificar.',
    certeza: 'Antes de verificar: quanta certeza você tem?', certeza1: 'Chute', certeza2: 'Acho que sim', certeza3: 'Tenho certeza',
    calibrou: 'Você tinha certeza e acertou: confiança bem calibrada.', surpresa: 'Você tinha certeza e não era isso. Ótimo: é a surpresa que mais ensina.',
    casoNovo: 'Caso novo', casoNovoTx: 'Outro lugar, a mesma ideia. Tente sem ver o raciocínio.', regraDiario: 'Para o diário', ideia: 'A ideia', termos: 'Palavras do caso',
    fimTitulo: 'Missão concluída', fimXp: '+{n} XP', fimNivel: 'Domínio: {n}', nivel1: 'Reconhecer', nivel2: 'Aplicar', nivel3: 'Transferir',
    nivelExp1: 'Você usou o raciocínio pronto em alguma etapa. Volte depois e resolva sem ele para subir de domínio.', nivelExp2: 'Resolveu as etapas sozinho. Jogue de novo errando no máximo uma pergunta e acerte o caso novo sem ajuda para chegar a Transferir.', nivelExp3: 'Resolveu tudo e ainda levou a ideia para um caso novo.',
    proxima: 'Próxima missão', paraEstante: 'Voltar à rede', retomando: 'Você parou aqui da última vez.',
    ordemCima: 'Subir', ordemBaixo: 'Descer', posicao: 'posição {a} de {b}',
    textoMaior: 'Texto maior', contraste: 'Mais contraste', animacoes: 'Animações', sons: 'Sons', metricas: 'Métricas anônimas', metricasTx: 'Ajudam a descobrir onde as pessoas travam. Nada que você digita sai do aparelho.',
    apagar: 'Apagar meu progresso neste aparelho', apagarQ: 'Tem certeza? Clique de novo para apagar.', apagado: 'Progresso apagado.', sim: 'Ligado', nao: 'Desligado', auto: 'Seguir o sistema',
    quemAxolotl: 'Axolotl, guia do laboratório', quemTeo: 'Téo, aprendiz', quemHana: 'Profa. Hana, pesquisadora',
    rodape: 'Axolotl.dl faz parte da Code Fauna. Gratuito e open source.', privacidade: 'Privacidade', termosUso: 'Termos de uso', ementa: 'Ementa', codigo: 'Código no GitHub',
    erroCarregar: 'Não deu para abrir o jogo. Tente atualizar a página.', semArmazenamento: 'Este navegador não deixa guardar o progresso. Dá para jogar, mas ele some ao fechar.',
    nivelNome1: 'Larva', nivelNome2: 'Neurônio aceso', nivelNome3: 'Camada escondida', nivelNome4: 'Rede funda', nivelNome5: 'Treinador de redes', nivelNome6: 'Arquiteto de modelos', nivelNome7: 'Mestre do Synapse', nivelNome8: 'Domador de gradientes', nivelNome9: 'Voz da atenção', nivelNome10: 'Lenda do Synapse',
  },
  en: {
    titulo: 'Free deep learning course, as a game · Axolotl.dl',
    voltarCf: 'Back to Code Fauna', ajustes: 'Settings', fechar: 'Close', idioma: 'Language', inicio: 'Home',
    lead: 'At the Synapse lab, a glass neural network has stopped learning. With Axolotl, you fix it piece by piece: tensors, neurons, gradients, convolutions, attention and transformers, training real networks in your browser.',
    comecar: 'Start the journey', continuar: 'Continue', continuarMissao: 'Continue: {m}', proximaMissao: 'Next mission:', primeiraVez: 'The first mission takes one minute.',
    xp: 'XP', nivel: 'Level', sequencia: 'Day streak', meta: 'Weekly goal', metaDias: '{a} of {b} days', semMeta: 'Set a goal',
    estante: 'The lab network', estanteTx: 'Each world is a glass neuron, in four layers. Each neuron has two missions; the last one in each layer closes the act with a challenge. When you finish, it lights up.',
    ato: 'Act {n}', mundo: 'World {n}', missoesDe: '{a} of {b} missions', travado: 'Finish world {n} to open', aberto: 'Open', completo: 'Complete',
    gavetas: 'Lab bench', revisao: 'Review', revisaoTx: '{n} cards for today', revisaoNada: 'Nothing for today', diario: 'Rule journal', diarioTx: '{n} rules written down',
    conquistas: 'Achievements', conquistasTx: '{a} of {b} glass beads', certificado: 'Certificate', certificadoTx: '{a} of {b} missions', jaSei: 'I know a bit', jaSeiTx: 'Quick test per act',
    projeto: 'Final project', projetoTx: 'Honest comparison',
    sumario: 'Contents', vaiSaber: 'By the end of this world you can', desafioAto: 'Act challenge', nova: 'New', emAndamento: 'In progress', concluida: 'Completed', pulada: 'Unlocked by the test',
    jogar: 'Play', jogarDeNovo: 'Play again', retomar: 'Resume', voltarEstante: 'Back to the network',
    passo: 'Step {a} of {b}', verificar: 'Check', seguir: 'Continue', pedirDica: 'Get a hint', dicaN: 'Hint {a} of {b}', exemplo: 'See the reasoning', comecarMissao: 'Start the mission',
    certo: 'That\'s it!', quase: 'Almost', ainda: 'Not yet', escolhaUma: 'Pick an option before checking.', escolhaAlgo: 'Mark at least one option.', classifiqueTodos: 'Pick a group for each item.', preenchaTudo: 'Fill in every cell.', digiteNumero: 'Type a number, such as 12 or 12.5.', treineAntes: 'Train the network before checking.', treineDeNovo: 'You changed a setting: train again before checking.',
    certeza: 'Before checking: how sure are you?', certeza1: 'Guess', certeza2: 'I think so', certeza3: 'I\'m sure',
    calibrou: 'You were sure and you were right: well-calibrated confidence.', surpresa: 'You were sure and it wasn\'t that. Great: this is the surprise that teaches most.',
    casoNovo: 'New case', casoNovoTx: 'Somewhere else, the same idea. Try without seeing the reasoning.', regraDiario: 'For the journal', ideia: 'The idea', termos: 'Words in this case',
    fimTitulo: 'Mission complete', fimXp: '+{n} XP', fimNivel: 'Mastery: {n}', nivel1: 'Recognise', nivel2: 'Apply', nivel3: 'Transfer',
    nivelExp1: 'You used the ready-made reasoning in some step. Come back later and solve it without it to level up.', nivelExp2: 'You solved the steps on your own. Play again with one wrong answer at most, and get the new case right without help to reach Transfer.', nivelExp3: 'You solved everything and carried the idea into a new case.',
    proxima: 'Next mission', paraEstante: 'Back to the network', retomando: 'You stopped here last time.',
    ordemCima: 'Move up', ordemBaixo: 'Move down', posicao: 'position {a} of {b}',
    textoMaior: 'Larger text', contraste: 'More contrast', animacoes: 'Animations', sons: 'Sounds', metricas: 'Anonymous metrics', metricasTx: 'They help find where people get stuck. Nothing you type leaves your device.',
    apagar: 'Delete my progress on this device', apagarQ: 'Are you sure? Click again to delete.', apagado: 'Progress deleted.', sim: 'On', nao: 'Off', auto: 'Follow the system',
    quemAxolotl: 'Axolotl, lab guide', quemTeo: 'Téo, apprentice', quemHana: 'Prof. Hana, researcher',
    rodape: 'Axolotl.dl is part of Code Fauna. Free and open source.', privacidade: 'Privacy', termosUso: 'Terms of use', ementa: 'Syllabus', codigo: 'Code on GitHub',
    erroCarregar: 'Could not open the game. Try reloading the page.', semArmazenamento: 'This browser won\'t let us save progress. You can play, but it is lost when you close it.',
    nivelNome1: 'Larva', nivelNome2: 'Lit neuron', nivelNome3: 'Hidden layer', nivelNome4: 'Deep network', nivelNome5: 'Network trainer', nivelNome6: 'Model architect', nivelNome7: 'Synapse master', nivelNome8: 'Gradient tamer', nivelNome9: 'Voice of attention', nivelNome10: 'Synapse legend',
  },
};

export function t(chave, vars) {
  let s = T[lang][chave] ?? T.pt[chave] ?? chave;
  if (vars) for (const [k, v] of Object.entries(vars)) s = s.replaceAll(`{${k}}`, v);
  return s;
}
