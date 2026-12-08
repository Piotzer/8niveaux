/* ======================================================================
   Textes des vidéos 2 à 8, en français, russe et anglais.
   La langue vient de l'adresse : niveauN_30s.html?lang=ru (fr par défaut).
   Chaque vidéo appelle T(n, textes_fr) et reçoit les textes de la langue.
   ====================================================================== */
const LANG = (new URLSearchParams(location.search).get('lang') || 'fr').slice(0, 2);
const FONTS = { fr:"Poppins, 'Fira Sans', 'DejaVu Sans', sans-serif", en:"Poppins, 'Fira Sans', 'DejaVu Sans', sans-serif",
                ru:"'Fira Sans', 'DejaVu Sans', sans-serif" };
const FONT_L = FONTS[LANG] || FONTS.fr;

const TEXTES = {
  2: {
    ru: { title:'Уровень 2 — Борец', motto:'Чем больше работаю, тем больше зарабатываю!', v1:'Меня повысили!',
          me1:'Меня тоже скоро!', v2:'Выпьем кофе?', me2:'Некогда!', why:'Зачем всё это?',
          endTitle:'Уровень 2 — Борец', endSub:'Быстрее, сильнее… но ради чего?', ring:'ДЗЫНЬ!' },
    en: { title:'Level 2 — Fighter', motto:'The harder I work, the more I earn!', v1:'I got a promotion!',
          me1:'Me too, soon!', v2:'Shall we grab a coffee?', me2:'No time!', why:'What’s the point?',
          endTitle:'Level 2 — Fighter', endSub:'Faster, stronger… but what for?', ring:'RING!' } },
  3: {
    ru: { title:'Уровень 3 — Искатель', q1:'Кто я?', q2:'Зачем?', v1:'Поможешь мне с переездом?',
          me:'Пока нет, надо дочитать книгу.', oups:'Ой!', endTitle:'Уровень 3 — Искатель', endSub:'Отложить книгу и сделать шаг.',
          books:['ПСИХО','МУДРОСТЬ','5D','Я','БЫТИЕ','ДЗЕН','КТО Я?','ПРОБУЖДЕНИЕ'] },
    en: { title:'Level 3 — Seeker', q1:'Who am I?', q2:'Why?', v1:'Coming to help me move?',
          me:'Not yet, I have to finish this book.', oups:'Oops!', endTitle:'Level 3 — Seeker', endSub:'Put the book down, take a step.',
          books:['PSYCH','WISDOM','5D','SELF','BEING','ZEN','WHO?','AWAKENING'] } },
  4: {
    ru: { title:'Уровень 4 — Личность', v1:'Доделаешь это к вечеру?', me:'Нет. Завтра утром.',
          v2:'Хочу рассказать тебе про свою неделю…', merci:'Спасибо.', endTitle:'Уровень 4 — Личность', endSub:'Жизнь начинается.',
          jars:['жить','копить','дарить'] },
    en: { title:'Level 4 — Personality', v1:'Can you finish this for tonight?', me:'No. Tomorrow morning.',
          v2:'I wanted to tell you about my week…', merci:'Thank you.', endTitle:'Level 4 — Personality', endSub:'Life begins.',
          jars:['live','save','give'] } },
  5: {
    ru: { title:'Уровень 5 — Игрок', go:'Ловите!', thanks:'Спасибо за школу!',
          endTitle:'Уровень 5 — Игрок', endSub:'Жизнь — это игра, в которую играют вместе.',
          balls:['школа','фестиваль','лес'], school:'ШКОЛА' },
    en: { title:'Level 5 — Player', go:'Catch!', thanks:'Thanks for the school!',
          endTitle:'Level 5 — Player', endSub:'Life is a game we play together.',
          balls:['school','festival','forest'], school:'SCHOOL' } },
  6: {
    ru: { title:'Уровень 6 — Маг', a:'Это ты виноват!', b:'Нет, ты!',
          endTitle:'Уровень 6 — Маг', endSub:'Куда идёт внимание, там растёт жизнь.' },
    en: { title:'Level 6 — Mage', a:'It’s your fault!', b:'No, yours!',
          endTitle:'Level 6 — Mage', endSub:'Where attention goes, life grows.' } },
  7: {
    ru: { title:'Уровень 7 — Творец', give:'Теперь ты!', endTitle:'Уровень 7 — Творец',
          endSub:'Что я могу создать для мира?', school:'ШКОЛА' },
    en: { title:'Level 7 — Creator', give:'Your turn!', endTitle:'Level 7 — Creator',
          endSub:'What can I create for the world?', school:'SCHOOL' } },
  8: {
    ru: { title:'Уровень 8 — Источник', thanks:'Спасибо.', endTitle:'Уровень 8 — Источник', endSub:'Просто быть рядом.' },
    en: { title:'Level 8 — Source', thanks:'Thank you.', endTitle:'Level 8 — Source', endSub:'Simply being here.' } }
};
// textes de la langue choisie ; une clé absente garde le texte français
function T(n, fr) { return Object.assign({}, fr, (TEXTES[n] || {})[LANG] || {}); }

// largeur d'un texte, pour adapter bulles et étiquettes à la langue
const _cv = document.createElement('canvas').getContext('2d'), _tw = {};
function textW(s, size, w = 600) {
  if (LANG === 'fr') return 0;   // le français garde exactement ses mises en page d'origine
  const k = s + '|' + size + '|' + w;
  if (!(k in _tw)) { _cv.font = `${w} ${size}px ${FONT_L}`; _tw[k] = _cv.measureText(s).width; }
  return _tw[k];
}
// taille de police réduite pour que le texte tienne dans maxW
const fitSize = (s, size, w, maxW) => { const tw = textW(String(s), size, w); return tw > maxW ? size * maxW / tw : size; };
