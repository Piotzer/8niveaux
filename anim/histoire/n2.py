"""Niveau 2, Combattant : l'histoire (34 scènes) et ses traductions."""
from base import *  # noqa: F401,F403
import base as B

LEVEL = 2
OUT = dict(shirt='#FFFFFF', pants='#34495E', tie='#E63946')
NEXT = '#3D3474'


def scenes():
    B.ST['level'], B.ST['out'] = LEVEL, OUT
    SC = []

    def S(cap, svg, fill=None, bub=False):
        SC.append(dict(cap=cap, svg=svg, fill=fill, bub=bub))

    SLEEP = dict(pillow='#FFFFFF', blanket='#457B9D')
    S('6 h 00.', bedroom() + place(sleep(SLEEP), 560, 1.05) + f'<rect x="1000" y="{GY - 150}" width="140" height="150" fill="#8D5B3C"{a()}/>' + alarm(1070, GY - 210))
    S('Il bondit hors du lit.', bedroom() + f'<rect x="200" y="{GY - 140}" width="420" height="60" fill="#8D5B3C"{a()}/><path d="M220 {GY - 140} Q300 {GY - 230} 420 {GY - 150}Z" fill="#457B9D"{a()}/>'
      + place(man('cheer', 'surpris'), 820) + f'<rect x="1000" y="{GY - 150}" width="140" height="150" fill="#8D5B3C"{a()}/>' + alarm(1070, GY - 210))
    S('Café avalé debout, cravate nouée en marchant.', room('#F3E9D8', '#CDB892')
      + f'<rect x="900" y="{GY - 190}" width="700" height="190" fill="#B9C3D6"{a()}/><rect x="900" y="{GY - 210}" width="700" height="24" fill="#8A8F98"{a()}/>'
      + f'<rect x="1300" y="{GY - 330}" width="110" height="120" rx="10" fill="#2A2D3A"{a()}/>' + clock(1500, 140, 50, 6, 20)
      + place(man('talk', 'determine'), 640) + cup(970, 300))
    S('Pour lui, tout s’arrache en luttant.', street() + place(man('run', 'determine', files=True), 820), fill='vision')
    S('Les autres courent ? Il court plus vite.', street() + colleague(300, '#4A5A6A', '#2A2420') + colleague(520, '#6A4A3A', '#3A2A20', long=True)
      + place(man('run', 'crie', files=True), 1060), fill='moteur')
    S('Au bureau, le voisin a une nouvelle.', office() + desk(140, 560) + screen(300, GY - 276) + colleague(560, '#2A9D8F', '#6B4226')
      + place(man('files', 'neutre'), 1000) + bubble(250, 120, 560, 110, 560, 262, 'J’ai eu une promotion !'), bub=True)
    S('Il ne se laisse pas distancer.', office() + desk(140, 560) + screen(300, GY - 276) + colleague(560, '#2A9D8F', '#6B4226')
      + place(man('files', 'determine'), 1000) + bubble(820, 110, 480, 110, 1000, 262, 'Moi aussi, bientôt !'), bub=True)
    S('En réunion, il promet plus.', office() + f'<rect x="200" y="70" width="520" height="320" fill="#FFFFFF"{a()}/><path d="M240 340 L360 300 L460 260 L560 180 L680 100" fill="none" stroke="#5E9150" stroke-width="8"/><path d="M660 96 L690 96 L686 124" fill="none" stroke="#5E9150" stroke-width="8"/>'
      + place(man('talk', 'sourire'), 860) + colleague(1180, '#2A2D3A', '#9A9A9A', seated=True) + colleague(1380, '#8C3F5E', '#3A2A20', long=True, seated=True) + desk(1080, 500, GY - 150, '#6B4129'))
    S('Les dossiers s’empilent, l’horloge s’emballe.', office() + place(man('sit', 'fatigue'), 700) + desk(300, 800) + pile(360, GY - 186, 9) + pile(920, GY - 186, 7)
      + clock(400, 110, 60, 3, 40, fast=True))
    S('Fin du mois : la paie tombe. Il la range, et repart.', office() + place(man('sit', 'neutre'), 700) + desk(300, 800) + pile(920, GY - 186, 7)
      + f'<g transform="rotate(-6 520 330)"><rect x="440" y="290" width="200" height="110" fill="#FFFFFF"{a()}/>{word(540, 340, "PAIE", 30, K)}<path d="M460 370 H620" stroke="{K}" stroke-width="3"/></g>', fill='argent')
    S('22 h. Il est encore là.', office(night=True) + place(man('sit', 'fatigue'), 700) + desk(300, 800) + pile(360, GY - 186, 10) + screen(860, GY - 276)
      + clock(400, 110, 60, 10, 0) + f'<circle cx="925" cy="{GY - 230}" r="160" fill="#7ED3A6" opacity="0.08"/>')
    S('Samedi : un dernier mail.', f'<rect width="{PW}" height="{PH}" fill="#BFE0F2"/><path d="M0 {GY - 40} Q860 {GY - 90} {PW} {GY - 40} V{PH} H0Z" fill="#A9C46C"/><circle cx="1500" cy="120" r="50" fill="#F6C85F"/>'
      + colleague(1200, '#E3A23E', '#6B4129', long=True, s=0.7) + colleague(1320, '#5E9150', '#3A2A20', s=0.55) + place(man('sit', 'fatigue'), 640)
      + f'<rect x="560" y="{GY - 150}" width="160" height="12" fill="#8A8F98"{a()}/><rect x="580" y="{GY - 250}" width="130" height="100" rx="6" fill="#2C3E66"{a()}/>')
    S('Le dîner se fait sans lui.', home() + f'<rect x="300" y="{GY - 170}" width="1000" height="26" fill="#8D5B3C"{a()}/>'
      + colleague(420, '#B8432F', '#6B4129', long=True, seated=True, s=0.85) + colleague(620, '#3A5BA0', '#3A2A20', seated=True, s=0.6) + colleague(800, '#E3A23E', '#3A2A20', seated=True, s=0.55)
      + f'<rect x="1030" y="{GY - 300}" width="24" height="300" fill="#6B4129"{a()}/><rect x="1030" y="{GY - 150}" width="130" height="22" fill="#6B4129"{a()}/>'
      + f'<rect x="1060" y="{GY - 196}" width="40" height="64" rx="6" fill="#2A2D3A"{a()}/>' + ''.join(cup(x, GY - 170, False) for x in (500, 700, 880)))
    S('Un collègue a besoin d’un coup de main.', office() + colleague(520, '#B8543A', '#3A2A20') + place(man('files', 'neutre'), 1000)
      + bubble(140, 120, 640, 110, 520, 262, 'Tu m’aides sur ce dossier ?'), bub=True)
    S('Chez lui, tout s’échange.', office() + colleague(520, '#B8543A', '#3A2A20') + place(man('talk', 'determine'), 1000)
      + bubble(560, 104, 680, 140, 1000, 262, 'Si tu me rends la pareille|vendredi.', 36), fill='rel')
    S('Une voisine passe.', office() + colleague(480, '#8C3F5E', '#3A2A20', long=True) + place(man('files', 'neutre'), 1000)
      + bubble(150, 120, 560, 110, 480, 262, 'On prend un café ?'), bub=True)
    S('Il n’a pas le temps.', office() + colleague(480, '#8C3F5E', '#3A2A20', long=True, mood='triste') + place(man('run', 'crie', files=True), 1100)
      + bubble(860, 110, 440, 100, 1080, 250, 'Pas le temps !'), bub=True)
    S('Vacances ? Reportées.', office() + f'<rect x="250" y="70" width="520" height="440" fill="#FFFFFF"{a()}/><rect x="250" y="70" width="520" height="70" fill="#E63946"{a()}/>{word(510, 122, "AOÛT", 40, "#FFFFFF")}'
      + ''.join(f'<rect x="{280 + (i % 7) * 68}" y="{160 + (i // 7) * 68}" width="56" height="56" fill="{"#F6C85F" if 9 <= i <= 15 else "#F3EFE8"}"{a()}/>' for i in range(35))
      + f'<path d="M300 250 L740 430 M740 250 L300 430" stroke="#E63946" stroke-width="12" stroke-linecap="round"/>' + place(man('stand', 'fatigue'), 1100))
    S('Le dos tire. Cinquième café.', office() + place(man('sit', 'fatigue'), 900) + desk(300, 800) + ''.join(cup(x, GY - 172, i == 4) for i, x in enumerate((420, 480, 540, 600, 660)))
      + battery(830, 70, 40))
    S('À la salle de sport, il pousse son corps comme une machine.', gym() + place(man('lift', 'crie'), 820) + battery(1080, 70, 20), fill='corps')
    S('La nuit, les chiffres tournent.', bedroom() + place(sleep(SLEEP), 560, 1.05)
      + ''.join(f'<text x="{x}" y="{y}" font-family="{SANS()}" font-weight="700" font-size="{fs}" fill="#8A8F98">{t}</text>' for x, y, t, fs in [(420, 160, '24/7', 52), (640, 110, '+15 %', 44), (860, 190, 'KPI', 48), (560, 250, '€', 60)]))
    S('Dehors, le monde a ses problèmes. Lui pense à tenir.', office() + colleague(1500, '#6A7A8A', '#2A2420', s=0.5)
      + f'<path d="M1160 40 Q1220 200 1160 330 H1240 Q1300 200 1240 40Z" fill="#B8543A"{a()}/><path d="M1680 40 Q1620 200 1680 330 H1600 Q1540 200 1600 40Z" fill="#B8543A"{a()}/>'
      + place(man('talk', 'determine'), 900, flip=True), fill='resp')
    S('Une crise éclate.', office() + f'<rect x="300" y="{GY - 260}" width="200" height="260" fill="#8A8F98"{a()}/>' + fire(400, GY - 260, 1.2)
      + colleague(700, '#2A9D8F', '#6B4226', mood='surpris') + colleague(900, '#8C3F5E', '#3A2A20', long=True, mood='surpris') + place(man('stand', 'surpris'), 1300))
    S('Il la règle en héros.', office() + f'<rect x="300" y="{GY - 260}" width="200" height="260" fill="#8A8F98"{a()}/>'
      + ''.join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#FFFFFF" opacity="0.8"/>' for x, y, r in [(400, 300, 50), (360, 260, 34), (450, 250, 40)])
      + place(man('cheer', 'sourire'), 760) + colleague(1100, '#2A9D8F', '#6B4226') + colleague(1300, '#8C3F5E', '#3A2A20', long=True)
      + bubble(920, 110, 460, 100, 1110, 262, 'Bravo, champion !'), bub=True)
    S('Puis le calme revient… et l’ennuie.', office() + place(man('sit', 'baille'), 700) + desk(300, 800) + clock(400, 110, 60, 3, 0))
    S('Alors, sans le voir, il recrée une crise.', office() + place(man('sit', 'determine'), 700) + desk(300, 800)
      + f'<g transform="rotate(28 960 {GY - 186})">{pile(900, GY - 186, 8)}</g>' + f'<path d="M820 {GY - 250} q60 -40 120 0" fill="none" stroke="{K}" stroke-width="5"/>', fill='piege')
    S('Et cette fois, il tombe.', office() + place(f'<g transform="rotate(-38 268 540)">{man("run", "crie")}</g>', 860)
      + ''.join(f'<g transform="rotate({r} {x} {y})"><rect x="{x}" y="{y}" width="70" height="90" fill="#FFFFFF"{a()}/></g>' for x, y, r in [(500, 120, -20), (640, 60, 15), (1100, 140, 30), (1250, 260, -12), (980, 40, 8)]))
    PAPERS = ''.join(f'<g transform="rotate({r} {x} {y})"><rect x="{x}" y="{y}" width="70" height="90" fill="#FFFFFF"{a()}/></g>' for x, y, r in [(400, GY - 40, -80), (560, GY - 30, 70), (1150, GY - 40, 85), (1300, GY - 30, -70)])
    S('Assis par terre, au milieu des feuilles.', office() + place(man('floor', 'triste'), 860) + battery(1180, 60, 0) + PAPERS
      + bubble(380, 140, 400, 110, 800, 330, 'À quoi bon ?'), bub=True)
    S('Pour la première fois, il s’arrête.', office() + place(man('floor', 'fatigue'), 860) + PAPERS)
    S('Première décision : fermer les crédits.', home() + f'<rect x="300" y="{GY - 170}" width="900" height="26" fill="#8D5B3C"{a()}/>'
      + ''.join(f'<rect x="{x}" y="{GY - 196}" width="90" height="26" fill="#FFFFFF"{a()}/>' for x in (360, 470, 1000, 1090)) + place(man('cut', 'determine'), 760))
    S('Il pose son attaché-case.', home() + place(man('stand', 'neutre'), 760)
      + f'<path d="M1000 {GY - 100} Q1030 {GY - 130} 1060 {GY - 100}" fill="none" stroke="{K}" stroke-width="6"/><rect x="960" y="{GY - 100}" width="140" height="100" rx="10" fill="#7A4A2A"{a()}/>')
    S('Et une question monte enfin.', home() + place(man('stand', 'neutre'), 760)
      + f'<rect x="960" y="{GY - 100}" width="140" height="100" rx="10" fill="#7A4A2A"{a()}/>'
      + bubble(900, 120, 520, 110, 830, 270, 'Que veux-je, moi ?', 42, think=True), fill='passage')
    S('Au-dessus, une porte s’entrouvre : le Chercheur.', stairs_door(NEXT) + place(man('step', 'neutre'), 600))
    S('Derrière lui, le bureau rapetisse.', f'<rect width="{PW}" height="{PH}" fill="#E8E2F0"/>'
      + ''.join(f'<rect x="{200 + i * 120}" y="{GY - (i + 1) * 70}" width="{1528 - i * 120}" height="70" fill="#C9A06A"{a()}/>' for i in range(5))
      + f'<rect x="60" y="{GY - 120}" width="120" height="120" fill="#B9C3D6"{a()}/>' + skyline(60, GY - 200, 120, 80)
      + place(man('step', 'sourire'), 1000, 0.75, GY - 280))
    return SC


def plans(SC):
    """versions 1 min 30 (toutes les scènes sauf deux) et 30 s (une scène par rubrique)"""
    bub = {i for i, sc in enumerate(SC) if sc['bub']}
    v90 = [(i, 3.0 if (sc['fill'] or i in bub) else 2.2) for i, sc in enumerate(SC) if i not in (28, 33)]
    v30 = [(1, 2.0), (3, 3.0), (4, 2.8), (9, 3.0), (14, 3.2), (19, 2.8), (21, 3.0), (25, 3.0), (31, 3.2)]
    return dict(v90=dict(items=v90, title=[1.5, 2.0], resume=3.0, recap=5.0), v30=dict(items=v30, title=[1.6], resume=0, recap=2.4))


INFO = {
    'fr': dict(num='Niveau 2', name='Combattant', motto='« Plus je bosse, plus je gagne. »', resume='Le Combattant, en résumé.',
               recap='Il gagne en luttant, et s’use à lutter. Pour monter : fermer les crédits et se demander ce qu’il veut, lui.',
               fiche=dict(vision='Tout s’arrache en luttant', moteur='Faire aussi bien que les autres', argent='Effort 24/7, paie à paie', rel='Donnant-donnant',
                          corps='Consommable', resp='Sa survie', piege='Le héros qui recrée des crises', passage='Fermer les crédits. « Que veux-je, moi ? »')),
    'ru': dict(num='Уровень 2', name='Борец', motto='«Чем больше работаю, тем больше зарабатываю.»', resume='Борец, в двух словах.',
               recap='Он выигрывает в борьбе и изнашивается в ней. Чтобы подняться: закрыть кредиты и спросить себя, чего хочет он сам.',
               fiche=dict(vision='Всё достаётся борьбой', moteur='Не отставать от других', argent='Труд 24/7, от зарплаты до зарплаты', rel='Ты мне — я тебе',
                          corps='Расходный материал', resp='Своё выживание', piege='Герой, который сам создаёт кризисы', passage='Закрыть кредиты. «А чего хочу я?»')),
    'en': dict(num='Level 2', name='Fighter', motto='“The harder I work, the more I earn.”', resume='The Fighter, in short.',
               recap='He wins by fighting, and wears himself out fighting. To move up: close the credit lines and ask what he himself wants.',
               fiche=dict(vision='Everything is won by fighting', moteur='Keeping up with the others', argent='Effort 24/7, paycheck to paycheck', rel='Tit for tat',
                          corps='Disposable', resp='His own survival', piege='The hero who recreates crises', passage='Close the credit lines. “What do I want?”')),
}

TR = {
    'ru': {
        '6 h 00.': '6:00.', 'Il bondit hors du lit.': 'Он вскакивает с кровати.', 'DRIIING': 'ДЗЫЫНЬ',
        'Café avalé debout, cravate nouée en marchant.': 'Кофе стоя, галстук завязывает на ходу.',
        'Pour lui, tout s’arrache en luttant.': 'Для него всё достаётся с боем.', 'Les autres courent ? Il court plus vite.': 'Другие бегут? Он бежит быстрее.',
        'Au bureau, le voisin a une nouvelle.': 'В офисе у соседа новость.', 'J’ai eu une promotion !': 'Меня повысили!',
        'Il ne se laisse pas distancer.': 'Он не даёт себя обогнать.', 'Moi aussi, bientôt !': 'И меня скоро!',
        'En réunion, il promet plus.': 'На совещании он обещает больше.', 'Les dossiers s’empilent, l’horloge s’emballe.': 'Папки растут, часы несутся.',
        'Fin du mois : la paie tombe. Il la range, et repart.': 'Конец месяца: пришла зарплата. Он убирает её — и снова в бой.', 'PAIE': 'ЗАРПЛАТА',
        '22 h. Il est encore là.': '22:00. Он всё ещё здесь.', 'Samedi : un dernier mail.': 'Суббота: ещё одно письмо.',
        'Le dîner se fait sans lui.': 'Ужинают без него.', 'Un collègue a besoin d’un coup de main.': 'Коллеге нужна помощь.',
        'Tu m’aides sur ce dossier ?': 'Поможешь мне с этим делом?', 'Chez lui, tout s’échange.': 'У него всё — обмен.',
        'Si tu me rends la pareille|vendredi.': 'Если в пятницу|поможешь мне.', 'Une voisine passe.': 'Заходит соседка.', 'On prend un café ?': 'Выпьем кофе?',
        'Il n’a pas le temps.': 'Ему некогда.', 'Pas le temps !': 'Некогда!', 'Vacances ? Reportées.': 'Отпуск? Отложен.', 'AOÛT': 'АВГУСТ',
        'Le dos tire. Cinquième café.': 'Спина ноет. Пятый кофе.', 'À la salle de sport, il pousse son corps comme une machine.': 'В спортзале он гоняет тело как машину.',
        'La nuit, les chiffres tournent.': 'Ночью в голове крутятся цифры.', 'Dehors, le monde a ses problèmes. Lui pense à tenir.': 'У мира свои проблемы. Он думает, как продержаться.',
        'Une crise éclate.': 'Вспыхивает кризис.', 'Il la règle en héros.': 'Он справляется как герой.', 'Bravo, champion !': 'Браво, чемпион!',
        'Puis le calme revient… et l’ennuie.': 'Потом всё стихает… и ему скучно.', 'Alors, sans le voir, il recrée une crise.': 'И, сам того не замечая, он создаёт новый кризис.',
        'Et cette fois, il tombe.': 'И на этот раз он падает.', 'Assis par terre, au milieu des feuilles.': 'Сидит на полу среди бумаг.', 'À quoi bon ?': 'Зачем всё это?',
        'Pour la première fois, il s’arrête.': 'Впервые он останавливается.', 'Première décision : fermer les crédits.': 'Первое решение: закрыть кредиты.',
        'Il pose son attaché-case.': 'Он ставит портфель.', 'Et une question monte enfin.': 'И наконец возникает вопрос.', 'Que veux-je, moi ?': 'А чего хочу я?',
        'Au-dessus, une porte s’entrouvre : le Chercheur.': 'Наверху приоткрывается дверь: Искатель.', 'Derrière lui, le bureau rapetisse.': 'Офис позади становится всё меньше.',
    },
    'en': {
        '6 h 00.': '6:00 a.m.', 'Il bondit hors du lit.': 'He leaps out of bed.', 'DRIIING': 'RIIING',
        'Café avalé debout, cravate nouée en marchant.': 'Coffee gulped standing, tie knotted on the move.',
        'Pour lui, tout s’arrache en luttant.': 'To him, everything must be fought for.', 'Les autres courent ? Il court plus vite.': 'Others run? He runs faster.',
        'Au bureau, le voisin a une nouvelle.': 'At the office, his neighbour has news.', 'J’ai eu une promotion !': 'I got a promotion!',
        'Il ne se laisse pas distancer.': 'He won’t be left behind.', 'Moi aussi, bientôt !': 'Me too, soon!',
        'En réunion, il promet plus.': 'In meetings, he promises more.', 'Les dossiers s’empilent, l’horloge s’emballe.': 'Files pile up, the clock races.',
        'Fin du mois : la paie tombe. Il la range, et repart.': 'Month end: payday. He puts it away and starts again.', 'PAIE': 'PAY',
        '22 h. Il est encore là.': '10 p.m. He’s still there.', 'Samedi : un dernier mail.': 'Saturday: one last email.',
        'Le dîner se fait sans lui.': 'Dinner goes on without him.', 'Un collègue a besoin d’un coup de main.': 'A colleague needs a hand.',
        'Tu m’aides sur ce dossier ?': 'Can you help me with this file?', 'Chez lui, tout s’échange.': 'With him, everything is a trade.',
        'Si tu me rends la pareille|vendredi.': 'If you return the favour|on Friday.', 'Une voisine passe.': 'A neighbour drops by.', 'On prend un café ?': 'Coffee?',
        'Il n’a pas le temps.': 'He has no time.', 'Pas le temps !': 'No time!', 'Vacances ? Reportées.': 'Holidays? Postponed.', 'AOÛT': 'AUGUST',
        'Le dos tire. Cinquième café.': 'His back aches. Fifth coffee.', 'À la salle de sport, il pousse son corps comme une machine.': 'At the gym, he drives his body like a machine.',
        'La nuit, les chiffres tournent.': 'At night, the numbers keep spinning.', 'Dehors, le monde a ses problèmes. Lui pense à tenir.': 'The world has its problems. He thinks about holding on.',
        'Une crise éclate.': 'A crisis breaks out.', 'Il la règle en héros.': 'He solves it like a hero.', 'Bravo, champion !': 'Well done, champ!',
        'Puis le calme revient… et l’ennuie.': 'Then calm returns… and bores him.', 'Alors, sans le voir, il recrée une crise.': 'So, without noticing, he creates a new crisis.',
        'Et cette fois, il tombe.': 'And this time, he falls.', 'Assis par terre, au milieu des feuilles.': 'Sitting on the floor among the papers.', 'À quoi bon ?': 'What’s the point?',
        'Pour la première fois, il s’arrête.': 'For the first time, he stops.', 'Première décision : fermer les crédits.': 'First decision: close the credit lines.',
        'Il pose son attaché-case.': 'He puts down his briefcase.', 'Et une question monte enfin.': 'And at last a question rises.', 'Que veux-je, moi ?': 'What do I want?',
        'Au-dessus, une porte s’entrouvre : le Chercheur.': 'Above, a door opens: the Seeker.', 'Derrière lui, le bureau rapetisse.': 'Behind him, the office shrinks.',
    },
}
