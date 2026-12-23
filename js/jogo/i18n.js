// Elephant.gov: textos fixos da interface em PT e EN. tx() lê os textos {pt, en} do conteúdo.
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
    titulo: 'Curso de governança de dados e IA grátis, jogando · Elephant.gov',
    voltarCf: 'Voltar para a Code Fauna', ajustes: 'Ajustes', fechar: 'Fechar', idioma: 'Idioma', inicio: 'Início',
    lead: 'No Arquivo Atlas, cada número tem dono, origem e significado, ou pelo menos deveria. Com a Elephant, você aprende governança de dados e de IA resolvendo casos: dois faturamentos oficiais, um cadastro triplicado, um modelo sem dono.',
    comecar: 'Começar a jornada', continuar: 'Continuar', continuarMissao: 'Continuar: {m}', primeiraVez: 'A primeira missão leva um minuto.',
    xp: 'XP', nivel: 'Nível', sequencia: 'Dias seguidos', meta: 'Meta da semana', metaDias: '{a} de {b} dias', semMeta: 'Definir meta',
    estante: 'A estante do Arquivo', estanteTx: 'Doze volumes em quatro prateleiras. Cada volume é um mundo com três missões; o último de cada prateleira fecha o ato com um desafio.',
    ato: 'Ato {n}', mundo: 'Mundo {n}', missoesDe: '{a} de {b} missões', travado: 'Conclua o mundo {n} para abrir', aberto: 'Aberto', completo: 'Completo',
    gavetas: 'Gavetas do arquivo', revisao: 'Revisão', revisaoTx: '{n} fichas para hoje', revisaoNada: 'Nada para hoje', diario: 'Diário de regras', diarioTx: '{n} regras anotadas',
    conquistas: 'Conquistas', conquistasTx: '{a} de {b} selos', certificado: 'Certificado', certificadoTx: '{a} de {b} missões', jaSei: 'Já sei um pouco', jaSeiTx: 'Teste rápido por ato',
    projeto: 'Projeto final', projetoTx: 'Plano de governança',
    sumario: 'Sumário', vaiSaber: 'Ao fim deste volume você sabe', desafioAto: 'Desafio do ato', nova: 'Nova', emAndamento: 'Em andamento', concluida: 'Concluída', pulada: 'Liberada pelo teste',
    jogar: 'Jogar', jogarDeNovo: 'Jogar de novo', retomar: 'Retomar', voltarEstante: 'Voltar à estante',
    passo: 'Passo {a} de {b}', verificar: 'Verificar', seguir: 'Seguir', pedirDica: 'Pedir dica', dicaN: 'Dica {a} de {b}', exemplo: 'Ver o raciocínio', comecarMissao: 'Começar a missão',
    certo: 'Isso!', quase: 'Quase', ainda: 'Ainda não', escolhaUma: 'Escolha uma ficha antes de verificar.', escolhaAlgo: 'Marque pelo menos uma ficha.', classifiqueTodos: 'Ponha cada item numa gaveta.', preenchaTudo: 'Preencha todas as células.', digiteNumero: 'Escreva um número, como 12 ou 12,5.', ativeRegra: 'Ligue pelo menos uma regra.',
    certeza: 'Antes de verificar: quanta certeza você tem?', certeza1: 'Chute', certeza2: 'Acho que sim', certeza3: 'Tenho certeza',
    calibrou: 'Você tinha certeza e acertou: confiança bem calibrada.', surpresa: 'Você tinha certeza e não era isso. Ótimo: é a surpresa que mais ensina.',
    casoNovo: 'Caso novo', casoNovoTx: 'Outro lugar, a mesma ideia. Tente sem ver o raciocínio.', regraDiario: 'Para o diário', ideia: 'A ideia', termos: 'Palavras do caso',
    fimTitulo: 'Missão concluída', fimXp: '+{n} XP', fimNivel: 'Domínio: {n}', nivel1: 'Reconhecer', nivel2: 'Aplicar', nivel3: 'Transferir',
    nivelExp1: 'Você usou o raciocínio pronto em alguma etapa. Volte depois e resolva sem ele para subir de domínio.', nivelExp2: 'Resolveu as etapas sozinho. Acerte o caso novo sem ajuda para chegar a Transferir.', nivelExp3: 'Resolveu tudo e ainda levou a ideia para um caso novo.',
    proxima: 'Próxima missão', paraEstante: 'Voltar à estante', retomando: 'Você parou aqui da última vez.',
    ordemCima: 'Subir', ordemBaixo: 'Descer', posicao: 'posição {a} de {b}',
    textoMaior: 'Texto maior', contraste: 'Mais contraste', animacoes: 'Animações', sons: 'Sons', metricas: 'Métricas anônimas', metricasTx: 'Ajudam a descobrir onde as pessoas travam. Nada que você digita sai do aparelho.',
    apagar: 'Apagar meu progresso neste aparelho', apagarQ: 'Tem certeza? Clique de novo para apagar.', apagado: 'Progresso apagado.', sim: 'Ligado', nao: 'Desligado', auto: 'Seguir o sistema',
    quemElephant: 'Elephant, arquivista-chefe', quemRafa: 'Rafa, analista aprendiz', quemCeleste: 'Dra. Celeste, auditora',
    rodape: 'Elephant.gov faz parte da Code Fauna. Gratuito e open source.', privacidade: 'Privacidade', termosUso: 'Termos de uso', ementa: 'Ementa', codigo: 'Código no GitHub',
    erroCarregar: 'Não deu para abrir o jogo. Tente atualizar a página.', semArmazenamento: 'Este navegador não deixa guardar o progresso. Dá para jogar, mas ele some ao fechar.',
    nivelNome1: 'Estagiário do arquivo', nivelNome2: 'Catalogador', nivelNome3: 'Guardião de dados', nivelNome4: 'Curador', nivelNome5: 'Auditor', nivelNome6: 'Conselheiro', nivelNome7: 'Arquivista-chefe',
  },
  en: {
    titulo: 'Free data and AI governance course, as a game · Elephant.gov',
    voltarCf: 'Back to Code Fauna', ajustes: 'Settings', fechar: 'Close', idioma: 'Language', inicio: 'Home',
    lead: 'At the Atlas Archive, every number has an owner, an origin and a meaning, or at least it should. With Elephant, you learn data and AI governance by solving cases: two official revenues, a triplicated record, a model nobody owns.',
    comecar: 'Start the journey', continuar: 'Continue', continuarMissao: 'Continue: {m}', primeiraVez: 'The first mission takes one minute.',
    xp: 'XP', nivel: 'Level', sequencia: 'Day streak', meta: 'Weekly goal', metaDias: '{a} of {b} days', semMeta: 'Set a goal',
    estante: 'The Archive shelves', estanteTx: 'Twelve volumes on four shelves. Each volume is a world with three missions; the last one on each shelf closes the act with a challenge.',
    ato: 'Act {n}', mundo: 'World {n}', missoesDe: '{a} of {b} missions', travado: 'Finish world {n} to open', aberto: 'Open', completo: 'Complete',
    gavetas: 'Archive drawers', revisao: 'Review', revisaoTx: '{n} cards for today', revisaoNada: 'Nothing for today', diario: 'Rule journal', diarioTx: '{n} rules written down',
    conquistas: 'Achievements', conquistasTx: '{a} of {b} seals', certificado: 'Certificate', certificadoTx: '{a} of {b} missions', jaSei: 'I know a bit', jaSeiTx: 'Quick test per act',
    projeto: 'Final project', projetoTx: 'Governance plan',
    sumario: 'Contents', vaiSaber: 'By the end of this volume you can', desafioAto: 'Act challenge', nova: 'New', emAndamento: 'In progress', concluida: 'Completed', pulada: 'Unlocked by the test',
    jogar: 'Play', jogarDeNovo: 'Play again', retomar: 'Resume', voltarEstante: 'Back to the shelves',
    passo: 'Step {a} of {b}', verificar: 'Check', seguir: 'Continue', pedirDica: 'Get a hint', dicaN: 'Hint {a} of {b}', exemplo: 'See the reasoning', comecarMissao: 'Start the mission',
    certo: 'That\'s it!', quase: 'Almost', ainda: 'Not yet', escolhaUma: 'Pick a card before checking.', escolhaAlgo: 'Mark at least one card.', classifiqueTodos: 'Put each item in a drawer.', preenchaTudo: 'Fill in every cell.', digiteNumero: 'Type a number, such as 12 or 12.5.', ativeRegra: 'Turn on at least one rule.',
    certeza: 'Before checking: how sure are you?', certeza1: 'Guess', certeza2: 'I think so', certeza3: 'I\'m sure',
    calibrou: 'You were sure and you were right: well-calibrated confidence.', surpresa: 'You were sure and it wasn\'t that. Great: this is the surprise that teaches most.',
    casoNovo: 'New case', casoNovoTx: 'Somewhere else, the same idea. Try without seeing the reasoning.', regraDiario: 'For the journal', ideia: 'The idea', termos: 'Words in this case',
    fimTitulo: 'Mission complete', fimXp: '+{n} XP', fimNivel: 'Mastery: {n}', nivel1: 'Recognise', nivel2: 'Apply', nivel3: 'Transfer',
    nivelExp1: 'You used the ready-made reasoning in some step. Come back later and solve it without it to level up.', nivelExp2: 'You solved the steps on your own. Get the new case right without help to reach Transfer.', nivelExp3: 'You solved everything and carried the idea into a new case.',
    proxima: 'Next mission', paraEstante: 'Back to the shelves', retomando: 'You stopped here last time.',
    ordemCima: 'Move up', ordemBaixo: 'Move down', posicao: 'position {a} of {b}',
    textoMaior: 'Larger text', contraste: 'More contrast', animacoes: 'Animations', sons: 'Sounds', metricas: 'Anonymous metrics', metricasTx: 'They help find where people get stuck. Nothing you type leaves your device.',
    apagar: 'Delete my progress on this device', apagarQ: 'Are you sure? Click again to delete.', apagado: 'Progress deleted.', sim: 'On', nao: 'Off', auto: 'Follow the system',
    quemElephant: 'Elephant, chief archivist', quemRafa: 'Rafa, apprentice analyst', quemCeleste: 'Dr Celeste, auditor',
    rodape: 'Elephant.gov is part of Code Fauna. Free and open source.', privacidade: 'Privacy', termosUso: 'Terms of use', ementa: 'Syllabus', codigo: 'Code on GitHub',
    erroCarregar: 'Could not open the game. Try reloading the page.', semArmazenamento: 'This browser won\'t let us save progress. You can play, but it is lost when you close it.',
    nivelNome1: 'Archive intern', nivelNome2: 'Cataloguer', nivelNome3: 'Data steward', nivelNome4: 'Curator', nivelNome5: 'Auditor', nivelNome6: 'Councillor', nivelNome7: 'Chief archivist',
  },
};

export function t(chave, vars) {
  let s = T[lang][chave] ?? T.pt[chave] ?? chave;
  if (vars) for (const [k, v] of Object.entries(vars)) s = s.replaceAll(`{${k}}`, v);
  return s;
}
