"""Niveau 1, Dormeur : l'histoire (30 scènes) et ses traductions."""
from base import *  # noqa: F401,F403
import base as B

LEVEL = 1
OUT = dict(shirt='#E76F51', pants='#457B9D')
NEXT = '#252D5C'


def rain():
    return ''.join(f'<line x1="{x}" y1="{y}" x2="{x - 14}" y2="{y + 40}" stroke="#6E8BA8" stroke-width="3" stroke-linecap="round"/>'
                   for x in range(60, PW, 90) for y in (60 + (x * 7) % 120, 260 + (x * 13) % 140))


def grey_street():
    s = f'<rect width="{PW}" height="{PH}" fill="#C9CFD8"/>' + skyline(0, 150, PW, 400)
    s += f'<rect x="0" y="{GY - 30}" width="{PW}" height="{PH - GY + 30}" fill="#9AA0A8"/><line x1="0" y1="{GY - 30}" x2="{PW}" y2="{GY - 30}" stroke="{K}" stroke-width="{SW}"/>'
    return s + rain()


def bus(x):
    return (f'<rect x="{x}" y="{GY - 300}" width="560" height="250" rx="30" fill="#E3A23E"{a()}/>'
            + ''.join(f'<rect x="{x + 30 + i * 105}" y="{GY - 270}" width="85" height="80" rx="8" fill="#BFE0F2"{a()}/>' for i in range(5))
            + f'<circle cx="{x + 120}" cy="{GY - 50}" r="34" fill="{K}"/><circle cx="{x + 440}" cy="{GY - 50}" r="34" fill="{K}"/>'
            + ''.join(f'<line x1="{x + 580}" y1="{GY - 240 + i * 50}" x2="{x + 680}" y2="{GY - 240 + i * 50}" stroke="{K}" stroke-width="4" stroke-linecap="round"/>' for i in range(3)))


def sofa_back(x=380, w=820):
    return f'<rect x="{x}" y="{GY - 330}" width="{w}" height="200" rx="30" fill="#8C5A4A"{a()}/>'


def sofa_front(x=380, w=820):
    return (f'<rect x="{x - 30}" y="{GY - 150}" width="{w + 60}" height="110" rx="24" fill="#A86A56"{a()}/>'
            f'<rect x="{x - 60}" y="{GY - 230}" width="80" height="200" rx="28" fill="#8C5A4A"{a()}/><rect x="{x + w - 20}" y="{GY - 230}" width="80" height="200" rx="28" fill="#8C5A4A"{a()}/>'
            f'<rect x="{x}" y="{GY - 40}" width="20" height="40" fill="{K}"/><rect x="{x + w - 20}" y="{GY - 40}" width="20" height="40" fill="{K}"/>')


def tv(x, y=GY - 360, glow=True, picture=''):
    s = f'<rect x="{x}" y="{y}" width="300" height="180" rx="10" fill="#1A1F33"{a()}/>'
    s += f'<rect x="{x + 14}" y="{y + 14}" width="272" height="152" fill="{"#3E6FA8" if glow else "#0B0F1C"}"/>' + picture
    s += f'<rect x="{x + 100}" y="{y + 180}" width="100" height="14" fill="{K}"/><rect x="{x - 20}" y="{y + 194}" width="340" height="{GY - y - 194}" fill="#6B4129"{a()}/>'
    if glow:
        s += f'<path d="M{x} {y + 160} L{x - 420} {GY} H{x + 300}Z" fill="#9FC3E8" opacity="0.18"/>'
    return s


def smoke():
    return ''.join(f'<ellipse cx="{x}" cy="{y}" rx="{r}" ry="{r * 0.6:.0f}" fill="#9A9AA6" opacity="0.25"/>' for x, y, r in [(700, 230, 110), (860, 170, 130), (1000, 240, 100)])


def letters(x, y, n, w_):
    s = ''
    for i in range(n):
        s += f'<g transform="rotate({(-1) ** i * (4 + i * 2)} {x + 90} {y - i * 18})"><rect x="{x}" y="{y - i * 18}" width="180" height="110" fill="#FFFFFF"{a()}/>'
        s += word(x + 90, y - i * 18 + 64, w_, 26, '#C0392B') + '</g>'
    return s


def card(x, y, rot=0):
    return f'<g transform="rotate({rot} {x + 50} {y + 32})"><rect x="{x}" y="{y}" width="100" height="64" rx="8" fill="#3A5BA0"{a()}/><rect x="{x}" y="{y + 14}" width="100" height="10" fill="{K}"/><rect x="{x + 10}" y="{y + 40}" width="30" height="12" fill="{GOLD}"/></g>'


def swamp():
    s = f'<ellipse cx="790" cy="{GY + 6}" rx="640" ry="70" fill="#6B7A4A" opacity="0.9"/>'
    s += ''.join(f'<path d="M{x} {GY + 10} q8 -60 0 -130" stroke="#3F5A2A" stroke-width="6" fill="none"/>' for x in (150, 190, 1380, 1420, 1450))
    s += f'<ellipse cx="1300" cy="{GY - 4}" rx="36" ry="24" fill="#5E9150"{a()}/><circle cx="1288" cy="{GY - 26}" r="9" fill="#FFFFFF"{a()}/><circle cx="1312" cy="{GY - 26}" r="9" fill="#FFFFFF"{a()}/>'
    s += ''.join(f'<circle cx="{x}" cy="{GY + y}" r="{r}" fill="#8A9A6A"{a()}/>' for x, y, r in [(500, -6, 10), (560, 8, 7), (1050, -2, 9)])
    return s


def pizza(x, y, n):
    return ''.join(f'<rect x="{x + i * 8}" y="{y - i * 22}" width="160" height="22" fill="#E9D9BC"{a()}/>' for i in range(n))


def curtains_open(sun=True):
    s = window(1100, 50, 520, 330, '#BFE0F2', '<circle cx="1500" cy="140" r="56" fill="#F6C85F"/>' if sun else '')
    s += f'<path d="M1040 30 Q1090 200 1040 400 H1110 Q1140 200 1110 30Z" fill="#B8543A"{a()}/><path d="M1680 30 Q1630 200 1680 400 H1610 Q1580 200 1610 30Z" fill="#B8543A"{a()}/>'
    s += f'<path d="M1100 380 L700 {GY} H1300 L1620 380Z" fill="#FFF4C8" opacity="0.35"/>'
    return s


def dark_home():
    return room('#2E3550', '#3C4262') + window(1260, 60, 300, 200, '#141A3A', '<circle cx="1500" cy="110" r="16" fill="#F0CB5E"/>')


def padlock(x, y):
    return f'<rect x="{x - 26}" y="{y - 6}" width="52" height="42" rx="6" fill="{GOLD}"{a()}/><path d="M{x - 16} {y - 6} V{y - 22} Q{x} {y - 44} {x + 16} {y - 22} V{y - 6}" fill="none" stroke="{K}" stroke-width="6"/>'


def scenes():
    B.ST['level'], B.ST['out'] = LEVEL, OUT
    SC = []

    def S(cap, svg, fill=None, bub=False):
        SC.append(dict(cap=cap, svg=svg, fill=fill, bub=bub))

    SLEEP = dict(pillow='#FFFFFF', blanket='#457B9D')
    BED = bedroom(night=False) + f'<rect x="1000" y="{GY - 150}" width="140" height="150" fill="#8D5B3C"{a()}/>'
    S('7 h 30. Le réveil sonne.', BED + place(sleep(SLEEP), 560, 1.05) + alarm(1070, GY - 210))
    S('Il appuie sur « encore un peu ».', BED + place(sleep(SLEEP), 560, 1.05) + alarm(1070, GY - 210, ring=False)
      + bubble(200, 110, 520, 100, 360, 330, 'Encore cinq minutes…', 36), bub=True)
    S('8 h 10. En retard, comme d’habitude.', bedroom(night=False) + place(man('stand', 'surpris'), 760) + clock(1100, 200, 70, 8, 10))
    S('Le bus part sans lui.', grey_street() + bus(1000) + place(man('stand', 'triste'), 600))
    S('Pour lui, la vie lui arrive.', grey_street() + place(man('talk', 'triste'), 760)
      + bubble(820, 110, 700, 110, 900, 262, 'Toujours sur moi que ça tombe !', 36), fill='vision', bub=True)
    S('Au bureau, le chef lui confie un dossier.', office() + colleague(520, '#2A2D3A', '#9A9A9A', mood='neutre') + place(man('files', 'fatigue'), 1000))
    S('Son seul but : tenir jusqu’au soir.', office() + place(man('sit', 'fatigue'), 700) + desk(300, 800) + pile(360, GY - 186, 3) + clock(400, 110, 60, 10, 12), fill='moteur')
    S('À la pause, on se plaint du chef.', office() + colleague(520, '#B8543A', '#3A2A20', mood='neutre') + place(man('stand', 'neutre'), 1000)
      + bubble(150, 120, 520, 110, 520, 262, 'Le chef est nul.'), bub=True)
    S('Pour lui, l’explication est simple.', office() + colleague(520, '#B8543A', '#3A2A20', mood='neutre') + place(man('talk', 'fatigue'), 1000)
      + bubble(700, 110, 640, 110, 1000, 262, 'C’est leur faute, à tous !'), bub=True)
    S('17 h pile. Il est déjà dehors.', office() + place(man('run', 'neutre'), 1100) + clock(400, 130, 70, 5, 0))
    S('Il s’offre une grande télé, à crédit.', room('#F3EFE8', '#CDBFA6') + f'<rect x="300" y="{GY - 300}" width="360" height="300" fill="#C9A06A"{a()}/>{word(480, GY - 140, "TV 65”", 48, K)}'
      + place(man('stand', 'sourire'), 1000) + card(1120, GY - 290, -15) + word(1300, 160, 'en 48 fois', 44, '#C0392B', anchor='start'))
    S('Puis viennent les relances.', home() + letters(300, GY - 260, 4, 'RELANCE') + place(man('stand', 'triste'), 1000), fill='argent')
    S('Le soir, avec un ami, ils se plaignent ensemble.', home() + sofa_back() + colleague(620, '#2A9D8F', '#6B4226', seated=True, mood='neutre') + place(man('sit', 'neutre'), 950) + sofa_front()
      + bubble(200, 110, 600, 100, 600, 300, 'Les patrons, tous pareils !', 34), bub=True)
    S('Ensemble, on tient le coup.', home() + sofa_back() + colleague(620, '#2A9D8F', '#6B4226', seated=True) + place(man('sit', 'sourire'), 950) + sofa_front()
      + bubble(800, 110, 700, 100, 960, 330, 'Et l’État, n’en parlons pas !', 34), fill='rel', bub=True)
    S('Le soir, la télé.', dark_home() + tv(1300) + sofa_back(200, 700) + place(man('sit', 'fatigue'), 560) + sofa_front(200, 700) + smoke())
    S('Sa compagne s’inquiète.', dark_home() + tv(1300) + sofa_back(200, 700) + place(man('sit', 'neutre'), 560) + sofa_front(200, 700)
      + colleague(1080, '#B8432F', '#6B4129', long=True, mood='triste') + bubble(860, 110, 400, 100, 1080, 262, 'Ça va, toi ?'), bub=True)
    S('Ce qu’il ressent reste bloqué.', dark_home() + tv(1300) + sofa_back(200, 700) + place(man('sit', 'neutre'), 560) + sofa_front(200, 700)
      + colleague(1080, '#B8432F', '#6B4129', long=True, mood='triste') + padlock(588, 450) + bubble(200, 110, 300, 100, 520, 300, 'Ça va.'), fill='corps', bub=True)
    S('Le monde va mal ? Il zappe.', dark_home() + tv(1300, picture=f'<path d="M1400 {GY - 220} L1440 {GY - 290} L1480 {GY - 220}Z" fill="#E0874A"/>{word(1450, GY - 330, "INFO", 24, "#FFFFFF")}')
      + sofa_back(200, 700) + place(man('sit', 'neutre'), 560) + sofa_front(200, 700) + f'<rect x="590" y="{GY - 230}" width="22" height="56" rx="6" fill="{K}"/>'
      + ''.join(f'<path d="M{660 + i * 30} {GY - 250 - i * 8} q12 -12 0 -24" fill="none" stroke="#9FC3E8" stroke-width="4"/>' for i in range(3)), fill='resp')
    S('Samedi : canapé, pizza.', dark_home() + tv(1300) + sofa_back(200, 700) + place(man('sit', 'sourire'), 560) + sofa_front(200, 700) + pizza(1000, GY - 30, 4))
    S('Un ami lui propose un projet.', home() + colleague(560, '#3A5BA0', '#3A2A20') + sofa_back(800, 700) + place(man('sit', 'neutre'), 1150) + sofa_front(800, 700)
      + bubble(160, 120, 640, 110, 560, 262, 'On se lance ensemble ?'), bub=True)
    S('Trop d’effort.', home() + colleague(560, '#3A5BA0', '#3A2A20', mood='triste') + sofa_back(800, 700) + place(man('sit', 'fatigue'), 1150) + sofa_front(800, 700)
      + bubble(900, 120, 520, 100, 1150, 330, 'Trop compliqué…'), bub=True)
    S('Son canapé est devenu un petit marais confortable.', home() + sofa_back(400, 760) + place(man('sit', 'sourire'), 780) + sofa_front(400, 760) + swamp(), fill='piege')
    S('Lundi. Et tout recommence.', BED + place(sleep(SLEEP), 560, 1.05) + alarm(1070, GY - 210))
    S('Un matin, une lettre : son poste est supprimé.', home() + place(man('stand', 'surpris'), 700)
      + f'<g transform="rotate(-6 1100 300)"><rect x="960" y="170" width="320" height="230" fill="#FFFFFF"{a()}/>{word(1120, 270, "POSTE", 34, "#C0392B")}{word(1120, 320, "SUPPRIMÉ", 34, "#C0392B")}</g>')
    S('Son premier réflexe ne change pas.', home() + place(man('talk', 'crie'), 700) + bubble(820, 110, 560, 110, 820, 262, 'C’est leur faute !', 40), bub=True)
    S('La nuit, l’écran éteint lui renvoie son reflet.', dark_home() + tv(1100, glow=False, picture=f'<g opacity="0.45" transform="translate(1250 {GY - 186}) scale(0.28) translate(-268 -540)">{man("stand", "neutre")}</g>')
      + place(man('stand', 'fatigue'), 600))
    S('Et une pensée nouvelle arrive.', dark_home() + tv(1100, glow=False) + place(man('stand', 'surpris'), 600)
      + bubble(160, 110, 680, 110, 560, 270, 'Et si… ça venait de moi ?', 40, think=True), fill='passage', bub=True)
    S('Il ouvre les rideaux.', room('#F3E9D8', '#CDB892') + curtains_open() + place(man('cheer', 'sourire'), 800))
    S('Il écrit ce qui dépend de lui.', room('#F3E9D8', '#CDB892') + curtains_open() + place(man('sit', 'determine'), 700) + desk(300, 800)
      + f'<g transform="rotate(-4 460 420)"><rect x="310" y="{GY - 232}" width="300" height="110" fill="#FFFFFF"{a()}/>{word(330, GY - 194, "Ce qui dépend de moi :", 22, K, anchor="start")}'
      + ''.join(f'<path d="M330 {GY - 172 + i * 18} H{550 - i * 40}" stroke="{K}" stroke-width="3"/>' for i in range(3)) + '</g>')
    S('Au-dessus, une porte : le Combattant.', stairs_door(NEXT) + place(man('step', 'neutre'), 600))
    return SC


def plans(SC):
    v90 = [(i, 3.0 if (sc['fill'] or sc['bub']) else 2.2) for i, sc in enumerate(SC)]
    fidx = {sc['fill']: i for i, sc in enumerate(SC) if sc['fill']}
    v30 = [(1, 2.0)] + [(fidx[k], d) for k, d in [('vision', 3.0), ('moteur', 2.8), ('argent', 3.0), ('rel', 3.2), ('corps', 2.8), ('resp', 3.0), ('piege', 3.0), ('passage', 3.2)]]
    return dict(v90=dict(items=v90, title=[1.5, 2.0], resume=3.0, recap=5.0), v30=dict(items=v30, title=[1.6], resume=0, recap=2.4))


INFO = {
    'fr': dict(num='Niveau 1', name='Dormeur', motto='« C’est leur faute. »', resume='Le Dormeur, en résumé.',
               recap='La vie lui arrive, et il la subit. Pour monter : se réveiller, et voir que ça vient de lui.',
               fiche=dict(vision='La vie m’arrive', moteur='Tenir la journée', argent='Crédits, jamais assez', rel='Ensemble pour survivre',
                          corps='Émotions bloquées', resp='Aucune', piege='Le petit marais confortable', passage='Se réveiller : « ça vient de moi »')),
    'ru': dict(num='Уровень 1', name='Спящий', motto='«Это они виноваты.»', resume='Спящий, в двух словах.',
               recap='Жизнь с ним случается, и он её терпит. Чтобы подняться: проснуться и увидеть, что всё идёт от него.',
               fiche=dict(vision='Жизнь со мной случается', moteur='Продержаться день', argent='Кредиты, вечно не хватает', rel='Вместе, чтобы выжить',
                          corps='Эмоции заперты', resp='Никакой', piege='Уютное болотце', passage='Проснуться: «это идёт от меня»')),
    'en': dict(num='Level 1', name='Sleeper', motto='“It’s their fault.”', resume='The Sleeper, in short.',
               recap='Life happens to him, and he puts up with it. To move up: wake up, and see that it comes from him.',
               fiche=dict(vision='Life happens to me', moteur='Getting through the day', argent='Loans, never enough', rel='Together to survive',
                          corps='Emotions locked away', resp='None', piege='The cosy little swamp', passage='Wake up: “it comes from me”')),
}

TR = {
    'ru': {
        '7 h 30. Le réveil sonne.': '7:30. Звонит будильник.', 'DRIIING': 'ДЗЫЫНЬ', 'Il appuie sur « encore un peu ».': 'Он жмёт «ещё чуть-чуть».',
        'Encore cinq minutes…': 'Ещё пять минут…', '8 h 10. En retard, comme d’habitude.': '8:10. Опаздывает, как обычно.',
        'Le bus part sans lui.': 'Автобус уходит без него.', 'Pour lui, la vie lui arrive.': 'Для него жизнь просто случается.',
        'Toujours sur moi que ça tombe !': 'Вечно всё на меня валится!', 'Au bureau, le chef lui confie un dossier.': 'В офисе начальник поручает ему дело.',
        'Son seul but : tenir jusqu’au soir.': 'Одна цель: дотянуть до вечера.', 'À la pause, on se plaint du chef.': 'На перерыве жалуются на начальника.',
        'Le chef est nul.': 'Начальник — ноль.', 'Pour lui, l’explication est simple.': 'Для него объяснение простое.', 'C’est leur faute, à tous !': 'Это все они виноваты!',
        '17 h pile. Il est déjà dehors.': 'Ровно 17:00. Он уже на улице.', 'Il s’offre une grande télé, à crédit.': 'Он покупает большой телевизор в кредит.',
        'en 48 fois': 'на 48 месяцев', 'Puis viennent les relances.': 'Потом приходят напоминания.', 'RELANCE': 'ДОЛГ',
        'Le soir, avec un ami, ils se plaignent ensemble.': 'Вечером они с другом жалуются вместе.', 'Les patrons, tous pareils !': 'Начальники все одинаковые!',
        'Ensemble, on tient le coup.': 'Вместе легче выстоять.', 'Et l’État, n’en parlons pas !': 'А про государство и говорить нечего!',
        'Le soir, la télé.': 'Вечером — телевизор.', 'Sa compagne s’inquiète.': 'Его подруга волнуется.', 'Ça va, toi ?': 'Ты как?',
        'Ce qu’il ressent reste bloqué.': 'Его чувства заперты.', 'Ça va.': 'Нормально.', 'Le monde va mal ? Il zappe.': 'В мире беда? Он переключает канал.',
        'INFO': 'НОВОСТИ', 'Samedi : canapé, pizza.': 'Суббота: диван, пицца.', 'Un ami lui propose un projet.': 'Друг предлагает ему проект.',
        'On se lance ensemble ?': 'Займёмся вместе?', 'Trop d’effort.': 'Слишком много усилий.', 'Trop compliqué…': 'Слишком сложно…',
        'Son canapé est devenu un petit marais confortable.': 'Его диван стал уютным болотцем.', 'Lundi. Et tout recommence.': 'Понедельник. И всё сначала.',
        'Un matin, une lettre : son poste est supprimé.': 'Однажды утром письмо: его должность сокращена.', 'POSTE': 'ДОЛЖНОСТЬ', 'SUPPRIMÉ': 'СОКРАЩЕНА',
        'Son premier réflexe ne change pas.': 'Первая реакция всё та же.', 'C’est leur faute !': 'Это они виноваты!',
        'La nuit, l’écran éteint lui renvoie son reflet.': 'Ночью в тёмном экране он видит своё отражение.', 'Et une pensée nouvelle arrive.': 'И приходит новая мысль.',
        'Et si… ça venait de moi ?': 'А что, если… дело во мне?', 'Il ouvre les rideaux.': 'Он открывает шторы.',
        'Il écrit ce qui dépend de lui.': 'Он записывает, что зависит от него.', 'Ce qui dépend de moi :': 'Что зависит от меня:',
        'Au-dessus, une porte : le Combattant.': 'Наверху дверь: Борец.',
    },
    'en': {
        '7 h 30. Le réveil sonne.': '7:30. The alarm rings.', 'DRIIING': 'RIIING', 'Il appuie sur « encore un peu ».': 'He hits “snooze”.',
        'Encore cinq minutes…': 'Five more minutes…', '8 h 10. En retard, comme d’habitude.': '8:10. Late, as usual.',
        'Le bus part sans lui.': 'The bus leaves without him.', 'Pour lui, la vie lui arrive.': 'To him, life just happens to him.',
        'Toujours sur moi que ça tombe !': 'It always falls on me!', 'Au bureau, le chef lui confie un dossier.': 'At work, the boss hands him a file.',
        'Son seul but : tenir jusqu’au soir.': 'His only goal: make it to the evening.', 'À la pause, on se plaint du chef.': 'On break, they complain about the boss.',
        'Le chef est nul.': 'The boss is useless.', 'Pour lui, l’explication est simple.': 'For him, the explanation is simple.', 'C’est leur faute, à tous !': 'It’s all their fault!',
        '17 h pile. Il est déjà dehors.': '5 p.m. sharp. He’s already out.', 'Il s’offre une grande télé, à crédit.': 'He treats himself to a big TV, on credit.',
        'en 48 fois': '48 instalments', 'Puis viennent les relances.': 'Then come the reminders.', 'RELANCE': 'OVERDUE',
        'Le soir, avec un ami, ils se plaignent ensemble.': 'In the evening, he and a friend complain together.', 'Les patrons, tous pareils !': 'Bosses are all the same!',
        'Ensemble, on tient le coup.': 'Together, they get by.', 'Et l’État, n’en parlons pas !': 'And don’t get me started on the government!',
        'Le soir, la télé.': 'Evenings: TV.', 'Sa compagne s’inquiète.': 'His partner worries.', 'Ça va, toi ?': 'Are you OK?',
        'Ce qu’il ressent reste bloqué.': 'What he feels stays locked inside.', 'Ça va.': 'Fine.', 'Le monde va mal ? Il zappe.': 'The world’s in trouble? He changes the channel.',
        'INFO': 'NEWS', 'Samedi : canapé, pizza.': 'Saturday: couch, pizza.', 'Un ami lui propose un projet.': 'A friend suggests a project.',
        'On se lance ensemble ?': 'Shall we start something?', 'Trop d’effort.': 'Too much effort.', 'Trop compliqué…': 'Too complicated…',
        'Son canapé est devenu un petit marais confortable.': 'His couch has become a cosy little swamp.', 'Lundi. Et tout recommence.': 'Monday. And it all starts again.',
        'Un matin, une lettre : son poste est supprimé.': 'One morning, a letter: his job is cut.', 'POSTE': 'JOB', 'SUPPRIMÉ': 'CUT',
        'Son premier réflexe ne change pas.': 'His first reflex doesn’t change.', 'C’est leur faute !': 'It’s their fault!',
        'La nuit, l’écran éteint lui renvoie son reflet.': 'At night, the dark screen shows his reflection.', 'Et une pensée nouvelle arrive.': 'And a new thought arrives.',
        'Et si… ça venait de moi ?': 'What if… it came from me?', 'Il ouvre les rideaux.': 'He opens the curtains.',
        'Il écrit ce qui dépend de lui.': 'He writes down what depends on him.', 'Ce qui dépend de moi :': 'What depends on me:',
        'Au-dessus, une porte : le Combattant.': 'Above, a door: the Fighter.',
    },
}
