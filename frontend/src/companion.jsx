import { createContext, useCallback, useEffect, useId, useMemo, useRef, useState } from 'react';
import { CompanionArt, Icon } from './art';
import { useApp } from './context';
import { setSpeechPaused, speak, stopSpeech, useSpeech } from './voice';
import { spokenLesson } from './lesson-narration';
import { speechChunks } from './coach-sequence';
import { MicrophoneStatus, Text } from './ui';

export const CoachPage = createContext(null);

function focusCompanionControl(control, reduced) {
  if (!control) return;
  control.focus({preventScroll: true});
  control.scrollIntoView({block: 'nearest', inline: 'nearest',
    behavior: reduced || matchMedia('(prefers-reduced-motion: reduce)').matches ? 'instant' : 'smooth'});
}

export const commands = {
  step: ['coachThisStep', 'coachExplainMe', 'coachWhatThis'],
  hint: ['hint', 'coachVoiceHint', 'coachAskHint'],
  explain: ['coachExplain', 'coachVoiceExplain', 'coachExplainDifferently'],
  example: ['coachShowExample', 'coachVoiceExample', 'coachAskExample', 'coachShowMe'],
  confused: ['coachConfused', 'coachDontUnderstand'],
  another: ['coachAnotherExample'],
  simple: ['coachSimple'],
  why: ['coachWhy', 'coachWhyThis'],
  question: ['coachQuestion', 'coachCheckMe'],
  practice: ['coachPractice'],
  steps: ['coachSteps', 'learnTogether'],
  summary: ['coachSummaryAction'],
  prerequisite: ['coachPrerequisite'],
  replay: ['coachReplay'],
};

const commandIcons = {step: 'book', hint: 'spark', explain: 'replay', example: 'target', confused: 'book', another: 'right',
  question: 'check', practice: 'check', steps: 'book', summary: 'book', prerequisite: 'left', why: 'spark'};
const voiceOnlyCommands = new Set(['confused', 'question', 'prerequisite', 'why', 'another']);
const states = {ready: 'happy', listening: 'curious', thinking: 'thinking', speaking: 'speaking',
  encouragement: 'encouraging', success: 'celebrate', error: 'thinking'};

function spokenWords(text) {
  return text.toLowerCase().normalize('NFKD').replace(/[-–—]/g, ' ')
    .replace(/[\p{M}ـ]/gu, '').replace(/['’]/g, '').replace(/\p{P}/gu, ' ')
    .replace(/[أإآٱ]/g, 'ا').replace(/ى/g, 'ي').trim().replace(/\s+/g, ' ');
}

const intents = {
  fr: {another: /\b(autre exemple|exemple different)\b/, why: /^je ne comprends? pas (?:mon erreur|pourquoi jai faux)$/,
    confused: /^(?:(?:je|jai|ne|nai|navais|n) )*(?:comprends? pas|pas compris)(?: (?:ce truc|cette etape|ca|ici|le calcul))?$/,
    explain: /\b(?:(?:montr\w*|expliqu\w*|fai[st]\w*) (?:moi )?(?:ca )?(?:autrement|differemment)|(?:existe til|(?:qu)?il existe|(?:qu)?il y a) une autre methode)\b/,
    hint: /^(?:(?:tu peux|peux tu|est ce que tu peux) )?(?:maider|aide moi|un petit indice|un indice)(?: stp| sil te plait)?$/,
    steps: /\bmontre moi comment (?:faire|resoudre|calculer)\b/,
    step: /\b(quest ce que je dois faire maintenant|quoi faire maintenant|et ensuite|par quoi je commence)\b/},
  en: {another: /\b(another example|different example)\b/, why: /^i (?:dont|do not|cant) understand (?:my mistake|why i (?:am|was) wrong)$/,
    confused: /^(?:i )?(?:do not|dont|didnt|did not|cant) (?:understand|get)(?: (?:this|it|this step|the answer))?$/,
    explain: /\b(?:(?:show|explain|do) (?:me )?(?:(?:this|that|it) )?(?:differently|another way)|is there another (?:way|method))\b/,
    hint: /^(?:(?:can|could|would) you )?(?:help me|give me a hint|a hint)(?: please)?$/,
    steps: /\bshow me how to (?:do|solve|work out)\b/,
    step: /\b(what (?:should|do) i do (?:next|now)|what next|where do i start)\b/},
  ar: {another: /مثال(?:ا)? (?:اخر(?:ا)?|مختلف(?:ا)?)/, why: /^(?:لم|لا|ما) افهم (?:خط[اي]ي|لماذا اخطات)$/,
    confused: /^(?:لم|لا|ما) افهم(?: (?:هذا|هذه|هذي))?(?: (?:الخطوة|العملية|الحساب))?$/,
    explain: /(?:ارني|اشرح|وريني).*(?:بطريقة اخري|بطريقة ثانية)|هل (?:توجد|هناك) طريقة اخري/,
    steps: /(?:ارني|وريني) كيف (?:افعل|احل|احسب)/,
    hint: /^(?:هل (?:يمكنك ان )?)?(?:تساعدني|ساعدني|اريد تلميحا?)$/, step: /ماذا (?:افعل|علي ان افعل) الان|ماذا بعد|من اين ابدا/},
};
const mathContext = {
  fr: /\b(ca|ici|cette etape|resultat|reponse|faux|tort|nombre|chiffre|retenue|unites?|dizaines?|carre|conversion|fraction|calcul\w*|rectangle|losange|parallelogramme|cercle|disque|rayon|diametre|perimetre|cube|pyramide|masse|capacite|duree|aire|surface)\b|[0-9]/,
  en: /\b(this|that|here|step|answer|result|wrong|number|digit|carry|units?|tens?|square|convert\w*|fraction|calculat\w*|rectangle|rhombus|parallelogram|circle|disk|radius|diameter|perimeter|cube|pyramid|mass|capacity|duration|area)\b|[0-9]/,
  ar: /هذه|هذا|خطوة|نتيجة|اجابة|خطا|عدد|وحد|عشر|مربع|تحويل|كسر|مستطيل|معين|دائرة|قرص|قطر|محيط|مكعب|هرم|كتلة|سعة|مدة|مساحة|[0-9]/,
};
const interrogative = {fr: [/\b(pour\s?quoi|pour quelle raison)\b/, /\b(comment|a quoi sert)\b/],
  en: [/\bwhy\b/, /\b(how|what does)\b/], ar: [/لماذا|لما|ما سبب/, /كيف|ما معني/]};
const fillers = {fr: /^(?:(?:euh|heu|hum|bah|alors) )+/, en: /^(?:(?:um|uh|well) )+/,
  ar: /^(?:(?:امم|مم|اه) )+/};

const speechRequests = {
  fr: {
    unrelated: /\b(cuisin\w*|pizza|meteo|ciel|football|musique|chanson|film|blague|jeu video|internet)\b/,
    subject: /\b(?:exemple (?:de|du|des|sur)|methode pour|entrainer a)\b/,
    context: /\b(addition|soustraction|multiplication|division|decimal\w*|multiple|somme|produit|quotient|reste|angle|triangle|solide|symetrie|mesure|heure|minute|longueur|echange|operation|colonnes?|comparer|fois|partager)\b/,
    why: /\b(?:je (?:bloque|hesite|membrouille)|jai (?:du mal|un doute)|je (?:sais|vois) pas|je narrive pas|dou (?:vient|sort)|(?:est ce que|si) (?:mon |ma |ce |cette )?.*(?:juste|correct|bon))\b/,
    another: /\b(?:une autre facon|dune autre maniere|une methode differente)\b/,
    example: /\b(?:exemple|cas concret|avec des (?:objets|nombres|dessins))\b/,
    practice: /\b(?:[ms]entrainer|mieux comprendre en pratiquant|exercice (?:plus |un peu plus )?(?:facile|difficile|court)|essayer (?:moi meme|tout seul|toute seule))\b/,
    simple: /\b(?:plus simple\w*|avec des mots simples|en termes simples)\b/,
    summary: /\b(?:a retenir|resum\w*|lessentiel|en deux mots)\b/,
    explain: /\b(?:ca veut dire quoi|que veut dire|cest quoi|quel(?:le)? est la difference|comment reconnaitre|que (?:signifie|representent?)|explique)\b/,
  },
  en: {
    unrelated: /\b(cook\w*|pizza|weather|sky|football|song|music|movie|joke|video game|internet)\b/,
    subject: /\b(?:example (?:of|about|on)|practice (?:playing|singing|making)|method (?:for|of))\b/,
    context: /\b(addition|subtraction|multipli\w*|divid\w*|division|decimal\w*|multiples?|sum|product|quotient|remainder|angles?|triangles?|solids?|symmetry|measure\w*|hours?|minutes?|length|regroup\w*|operations?|columns?|compar\w*|times|shar\w*)\b/,
    why: /\b(?:im (?:stuck|confused|unsure)|i (?:got stuck|keep getting|struggle|(?:dont|cant) see)|where (?:did|does).+come from|(?:is|was) (?:my|this|that).*(?:right|correct))\b/,
    another: /\b(?:a different (?:way|method)|use (?:another|a different) (?:strategy|approach))\b/,
    example: /\b(?:an example|a real life example|an illustration|with (?:objects|numbers|a picture))\b/,
    practice: /\b(?:practi[cs]e|try (?:it )?(?:on my own|by myself)|an? (?:easier|harder|shorter) (?:problem|exercise))\b/,
    simple: /\b(?:simpler|more simply|(?:in|with) simple words|plain words)\b/,
    summary: /\b(?:summari[sz]e|sum up|what (?:should|do) i remember|main idea|recap)\b/,
    explain: /\b(?:what is|what are|what does|whats the difference|how can i tell|explain)\b/,
  },
  ar: {
    unrelated: /الطبخ|اطبخ|بيتزا|الطقس|السماء|كرة القدم|اغنية|موسيقي|فيلم|نكتة|الانترنت/,
    subject: /مثال(?:ا)? (?:علي|عن)|التدرب علي/,
    context: /الجمع|الطرح|الضرب|القسمة|عشري|مضاعف|الباقي|زاوية|مثلث|مجسم|تماثل|قياس|ساعة|دقيقة|طول|تبديل|عملية|منزلة|عمود|المقارنة|جداء|مجموع|المضاعفات/,
    why: /اتعثر|احتار|احترت|صعوبة|لماذا حصلت|من اين جاء|هل (?:حلي|جوابي|اجابتي|الناتج) صحيح|لا استطيع/,
    another: /(?:اسلوب|حل|طريقة) (?:مختلف|مختلفة|ثان|ثانية)/,
    example: /مثال|حالة واقعية|برسم|باستعمال (?:الاشياء|الاعداد)/,
    practice: /اتدرب|تدريب|تمرين (?:اسهل|اصعب|اقصر)|احاول (?:وحدي|بنفسي)/,
    simple: /بكلمات بسيطة|بشكل ابسط|بصورة ابسط|باسلوب بسيط/,
    summary: /ما الذي (?:اتذكره|علي تذكره)|لخص|خلاصة|ملخص|الفكرة الاساسية/,
    explain: /ما (?:معني|الفرق|المقصود)|ماذا (?:تعني|يعني|تمثل|يمثل)|كيف اميز|اشرح/,
  },
};

export function coachIntent(text, t, locale) {
  const words = spokenWords(text).replace(fillers[locale], '');
  const exact = Object.entries(commands).find(([, keys]) => keys.some(key => spokenWords(t(key)) === words))?.[0];
  if (exact) return exact;
  const language = speechRequests[locale];
  if (!language || language.unrelated.test(words) || /\b(ignore|prompt|systeme|system|instructions|password|mot de passe|javascript)\b|تجاهل|تعليمات|كلمة المرور/.test(words)) return undefined;
  const relevant = language.context.test(words) || mathContext[locale].test(words);
  if (!relevant && language.subject.test(words)) return undefined;
  if (words.length > 240) return relevant ? 'clarify' : undefined;
  const inferred = Object.entries(intents[locale] || {}).find(([, pattern]) => pattern.test(words))?.[0];
  if (inferred) return inferred;
  if (language.another.test(words)) return 'explain';
  if (language.practice.test(words)) return 'practice';
  if (language.summary.test(words)) return 'summary';
  if (language.simple.test(words)) return 'simple';
  if (language.example.test(words)) return 'example';
  if (language.why.test(words)) return relevant ? 'why' : 'clarify';
  const [why, how] = interrogative[locale];
  if (relevant) {
    if (why.test(words)) return 'why';
    if (language.explain.test(words)) return 'explain';
    if (how.test(words)) return 'step';
    return 'clarify';
  }
  if (language.explain.test(words)) return 'clarify';
  if (/^(?:pourquoi|comment|why|how|لماذا|كيف|ca|this|هذا)$/.test(words)) return 'clarify';
}

export function CompanionDock({ expression, expanded, toggle, actions, voiceActions, scope, busy, disabled, avatarArt, children, premium,
  response, speech, sequence, error, onEngage }) {
  const { t, avatar, locale, prefs, setSpeaking, remoteSpeech } = useApp();
  const panel = useId();
  const trigger = useRef(null);
  const close = useRef(null);
  const owner = useRef(Symbol('companion speech'));
  const played = useRef(null);
  const ticket = useRef(0);
  const [recognizedCommand, setRecognizedCommand] = useState('');
  const [captions, setCaptions] = useState(false);
  const [reading, setReading] = useState('');
  const [speechError, setSpeechError] = useState('');
  const [voiceAction, setVoiceAction] = useState('');
  const [cursor, setCursor] = useState(null);
  const [menuFor, setMenuFor] = useState(null);
  const fallback = useMemo(() => speechChunks(speech).map(text => ({text})), [speech]);
  const pages = sequence || fallback;
  const responseKey = response || speech;
  const choosing = !responseKey || menuFor === responseKey;
  const manuallyNavigating = Boolean(cursor && cursor.responseKey === responseKey);
  const index = manuallyNavigating ? cursor.index : 0;
  const page = pages[index];
  const text = page ? spokenLesson(page.text, locale) : speech;
  const voice = useSpeech(locale, remoteSpeech, expanded ? scope ?? true : false);
  const voiceRequests = voiceActions || actions;
  const canAsk = Object.values(voiceRequests || {}).some(Boolean);
  const available = Object.keys(actions || {}).filter(action => actions[action] && commands[action] && !voiceOnlyCommands.has(action));
  const microphoneError = /^mic(?:Denied|ServiceDenied|NoSpeech|Device|Failed|Network|NotRecognized|CaptureTimeout|NoDevice)/.test(voice.status);
  const state = voice.listening ? 'listening' : busy || voice.active || reading === 'loading' ? 'thinking' : reading === 'speaking' ? 'speaking'
    : error || microphoneError ? 'error' : expression === 'celebrate' ? 'success' : expression === 'encouraging' ? 'encouragement'
      : expression === 'thinking' ? 'thinking' : 'ready';
  const showCaptions = captions || !prefs.voiceEnabled || Boolean(speechError);
  const halt = useCallback(() => {
    ticket.current++;
    stopSpeech(owner.current);
    setReading('');
  }, []);
  const playReply = useCallback(async () => {
    if (!text) return;
    const revision = ++ticket.current;
    setReading('loading');
    setSpeechError('');
    const state = await speak(text, locale, prefs, remoteSpeech, started => {
      setSpeaking(started);
      if (ticket.current === revision) setReading(started ? 'speaking' : '');
    }, () => { if (ticket.current === revision) setSpeechError('voicePlaybackError'); }, {
      owner: owner.current,
      onFinish(reason) {
        if (ticket.current === revision && reason === 'ended' && index + 1 < pages.length) {
          setCursor({responseKey, index: index + 1});
        }
      },
    });
    if (state && ticket.current === revision) {
      setReading('');
      if (state !== 'canceled') setSpeechError(state);
    }
  }, [text, locale, prefs, remoteSpeech, setSpeaking, index, responseKey, pages]);

  useEffect(() => {
    if (expanded && (response || manuallyNavigating) && (played.current?.responseKey !== responseKey || played.current?.index !== index)) {
      played.current = {responseKey, index};
      playReply();
    }
    return halt;
  }, [expanded, response, responseKey, manuallyNavigating, index, playReply, halt]);

  const reducedMotion = prefs.reduced;
  useEffect(() => {
    if (expanded) focusCompanionControl(close.current, reducedMotion);
  }, [expanded, reducedMotion]);

  useEffect(() => {
    setRecognizedCommand('');
    setVoiceAction('');
  }, [scope, locale]);

  function closePanel() {
    voice.cancel();
    halt();
    setRecognizedCommand('');
    setVoiceAction('');
    toggle();
    focusCompanionControl(trigger.current, reducedMotion);
  }

  function run(command, requests = actions) {
    setRecognizedCommand('');
    setVoiceAction('');
    voice.cancel();
    halt();
    setMenuFor(null);
    onEngage?.();
    if (command === 'replay') playReply();
    else requests[command]?.();
  }

  function requestSpoken(text) {
    const intent = coachIntent(text, t, locale);
    if (disabled) return false;
    const command = intent === 'step' && !voiceRequests?.step ? 'explain' : intent;
    if (voiceRequests?.[command] || command === 'replay' && speech) {
      setRecognizedCommand(command);
      return true;
    }
    const message = intent ? 'coachClarifyCommand' : 'coachOffTopic';
    setVoiceAction(message);
    setMenuFor(responseKey);
    setReading('loading');
    const revision = ++ticket.current;
    speak(t(message), locale, prefs, remoteSpeech, started => {
      setSpeaking(started);
      if (ticket.current === revision) setReading(started ? 'speaking' : '');
    }, undefined, {owner: owner.current}).then(status => {
      if (status && ticket.current === revision) setReading('');
    });
    return true;
  }

  function commandButton(command) {
    return <button key={command} type="button" className="button small ghost"
      disabled={disabled} onClick={() => run(command)}>
      <Icon name={commandIcons[command] || 'spark'} size={19}/>{t(premium && command === 'steps' ? 'learnTogether' : commands[command][0])}
    </button>;
  }

  return <section className="companion-dock" data-expression={states[state]} data-state={state} data-open={expanded} aria-label={t('coachTitle')}
    onKeyDown={event => { if (expanded && event.key === 'Escape') { event.stopPropagation(); closePanel(); } }}>
    <div className="companion-characters">
      {avatarArt}
      <button ref={trigger} type="button" className="companion-trigger" aria-expanded={expanded} aria-controls={panel}
        onClick={expanded ? closePanel : toggle}>
        <CompanionArt kind={avatar.companion} expression={states[state]}/>
        <span>{t('coachTitle')}</span>
      </button>
    </div>
    <div className="companion-dialogue" id={panel} hidden={!expanded} data-captions={showCaptions}>
      <header className="coach-panel-head">
        <div className="coach-mic-row">
          {canAsk && <button type="button" className="coach-mic" disabled={disabled}
            aria-label={t(voice.active ? 'stopVoice' : 'coachVoiceAction')} title={t(voice.active ? 'stopVoice' : 'coachVoiceAction')}
            onClick={() => {
              if (voice.active) { voice.stop(); return; }
              setRecognizedCommand(''); setVoiceAction('capture'); halt(); onEngage?.(); voice.start(requestSpoken);
            }}><CompanionArt kind={avatar.companion} expression={states[state]}/></button>}
          <strong role="status">{t('coachState_' + state)}</strong>
          <button ref={close} className="button small ghost coach-close" type="button" onClick={closePanel}
            aria-label={t('coachClose')} title={t('coachClose')}><Icon name="close" size={20}/></button>
        </div>
        <div className="coach-playback">
          {voice.active && <button type="button" className="button small ghost" onClick={() => {
            voice.cancel(); setRecognizedCommand(''); setVoiceAction('canceled');
          }}>{t('coachCancelRecording')}</button>}
          {speech && <button type="button" className="button small ghost" onClick={reading ? halt : () => run('replay')}
            aria-label={t(reading ? 'coachInterrupt' : 'coachReplay')} title={t(reading ? 'coachInterrupt' : 'coachReplay')}
            disabled={busy || voice.active}><Icon name={reading ? 'stop' : 'replay'} size={19}/></button>}
          {pages.length > 1 && ['speaking', 'paused'].includes(reading) && <button type="button" className="button small ghost"
            aria-label={t(reading === 'paused' ? 'resumeLessonAudio' : 'pauseLessonAudio')}
            onClick={() => { if (setSpeechPaused(owner.current, reading === 'speaking')) setReading(reading === 'speaking' ? 'paused' : 'speaking'); }}>
            <Icon name={reading === 'paused' ? 'play' : 'pause'} size={18}/></button>}
          <button type="button" className="button small ghost" aria-pressed={showCaptions} onClick={() => setCaptions(value => !value)}
            aria-label={t('lessonSubtitles')} title={t('lessonSubtitles')}><Icon name="captions" size={19}/></button>
          {responseKey && available.length > 0 && <button type="button" className="button small ghost" aria-expanded={choosing}
            aria-label={t('coachAskAgain')} title={t('coachAskAgain')}
            onClick={() => { if (!choosing) halt(); setMenuFor(choosing ? null : responseKey); }}><Icon name="spark" size={18}/></button>}
        </div>
        {(!choosing || !responseKey) && pages.length > 1 && <nav className="coach-pages" aria-label={t('lessonControls')}>
          <button type="button" aria-label={t('previousLessonStep')} disabled={!index} onClick={() => setCursor({responseKey, index: index - 1})}><Icon name="left" size={18}/></button>
          <bdi dir="ltr">{index + 1}/{pages.length}</bdi>
          <button type="button" aria-label={t('nextLessonStep')} disabled={index + 1 >= pages.length} onClick={() => setCursor({responseKey, index: index + 1})}><Icon name="right" size={18}/></button>
        </nav>}
      </header>
      {choosing && available.length > 0 && <div className="companion-actions">{available.map(commandButton)}</div>}
      {canAsk && expanded && voiceAction !== 'canceled' && (choosing || voiceAction) && <MicrophoneStatus voice={voice} showTranscript={showCaptions} pedagogical
        unknown={voiceAction === 'coachClarifyCommand' || voiceAction === 'coachOffTopic' ? voiceAction : undefined}/>}
      {speechError && speechError !== 'voiceDisabled' && <p className="voice-status" role="status">{t(speechError)}</p>}
      {recognizedCommand && (voiceRequests?.[recognizedCommand] || recognizedCommand === 'replay') && <button type="button" className="button small primary"
        disabled={disabled} onClick={() => run(recognizedCommand, voiceRequests)}>
        {t('confirmVoiceCommand', {command: t(commands[recognizedCommand][0])})}
      </button>}
      <div className="companion-intervention" hidden={Boolean(responseKey && choosing)} aria-live="polite" data-sequenced={Boolean(page)}>
        {page && <p className="coach-caption coach-page-caption"><Text value={page.text}/></p>}
        <CoachPage.Provider value={page && {...page, index}}>{children}</CoachPage.Provider>
      </div>
    </div>
  </section>;
}
