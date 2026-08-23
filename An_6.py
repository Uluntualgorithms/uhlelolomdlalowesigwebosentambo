"""IsiZulu Hangman — a self-contained Streamlit learning game.

Run locally with: streamlit run app.py
"""
from __future__ import annotations

import random
import streamlit as st

st.set_page_config(page_title="Sindisa Nansi Indoda. Ingalengi Emthini", page_icon="🪢", layout="wide")

# The supplied vocabulary is deliberately kept in the source file so the app has
# no data-file dependency when it is deployed.
WORDS = """ibhubesi indlovu indlulamithi impisi ingwe ufudu unogwaja igundane inkawu inyoka ingwenya ihhashi imbuzi injomane umgede ubumba imvu inkomo ingulube inkukhu idada inyoni isicabucabu ufezela umfula ulwandle ichibi intaba ihlathi isihlahla imbali utshani itshe isihlabathi izulu ilanga inyanga inkanyezi ifu umoya umlilo amanzi umhlaba ikhaya isikole incwadi usiba ukhezo isihlalo ukhamba umnyango isicathulo ibhodwe ipulazi umgwaqo imoto ibhasi indiza isitimela ibhayisikili isikebhe umakhalekhukhwini umsakazo umabonakude umngane umama ubaba ugogo umkhulu udadewethu umfowethu ingane umndeni umakhelwane umfundisi umfundi udokotela umhlengikazi iphoyisa umlimi umpheki umculi umbhali umdlali thanda zonda ethaba enama khala hleka cula giya dlala funda bhala bala khuluma lalela buka yidla phuza lala vuka gijima gibela vula vala geza pheka thenga thengisa nika thatha bamba phonsa donsa dudula siza funa thola lahla gcina yakha lungisa qala qeda buza phendula cabanga khumbula ukhohlwa sebenza phumula sukuma hlala shesha mnandi dala qatha buthaka isifundiswa izazi abacwaningi isiphukuphuku kude phezulu phansi ngaphambili emuva ngaphakathi ngaphandle manje namuhla izolo kusasa ekuseni ntambama ebusuku umbala uthando ukwethaba usizi isililo ulaka ukwesaba ithemba inhlanhla imfihlo iphupho umbuzo impendulo indaba ingoma umdlalo umfanekiso isithombe isipho imali isiphongo isiphundu ukhakhayi umkhakha indima igolide ithusi umcebo imfuyo isikhathi usuku isonto unyaka ingalo umcimbi ingubo umgcagco umngcwabo ikhanda ubuso umlobokazi idikazi itshitshi ibhungu umabo izibizo isikhova izilwane iso indlebe ikhala umlomo izinyo ulimi intamo ihlombe iphaphu isandla umunwe isisu umhlane umlenze idolo unyawo uzwane inhliziyo igazi ithambo isikhumba isinkwa uphuthu inyama inhlanzi iqanda ubisi ushizi amadombolo ushukela usawoti umendo yenda isithelo ikhabe ubhatata amazambane ummbila ubhontshisi isobho uju umkhovu ikati igwababa uklebe ufeleba ukhozi klwebha izikhova intuthu inkosi induna iklabishi izintaba ukuthula ilishwa inyosi uvemvane intethe impukane umiyane isikhonyane ingonyama imvubu indlovukazi umkhomazi inkomazi isilo ichalaha ixhegu inxele impandla uqhoqhoqho inhlabathi idube izimbali ichide iqhude isikhukhukazi amachwane uphahla izindonga geleza intshontsho uxamu gxila xoxa gxeka mila lima imililo yenga ndinda nambitheka zwakala""".split()
WORDS = sorted(set(WORDS))
ALPHABET = list("abcdefghijklmnopqrstuvwxyz")
MAX_MISSES = 6

# Word-length "difficulty tiers", one per isiwombe (stage). Early stages draw
# only short, easy words; later stages draw progressively longer ones. A
# stage number beyond the last tier keeps using the final (hardest) tier.
STAGE_TIERS = [
    (3, 4),
    (5, 5),
    (6, 6),
    (7, 7),
    (8, 8),
    (9, 10),
    (11, 17),
]


def _words_for_stage(stage: int) -> list[str]:
    lo, hi = STAGE_TIERS[min(max(stage, 1) - 1, len(STAGE_TIERS) - 1)]
    pool = [w for w in WORDS if lo <= len(w) <= hi]
    return pool or WORDS


def choose_word(stage: int) -> str:
    previous = st.session_state.get("word")
    pool = _words_for_stage(stage)
    choices = [word for word in pool if word != previous] or pool
    return random.choice(choices)


def _load_round(stage: int) -> None:
    word = choose_word(stage)
    # A starting letter makes this suitable for L1, L2 and L3 learners.
    st.session_state.word = word
    st.session_state.revealed = {random.choice(list(set(word)))}
    st.session_state.guessed = set()
    st.session_state.misses = []
    st.session_state.hint_used = False
    st.session_state.round = stage
    st.session_state.lost = False
    st.session_state.won = False


def start_round() -> None:
    """Begin the next isiwombe (stage) — used at game start and after a win."""
    _load_round(st.session_state.get("round", 0) + 1)


def retry_round() -> None:
    """Try the current isiwombe again after a loss — the stage does NOT advance."""
    _load_round(st.session_state.get("round", 1))


def new_game() -> None:
    st.session_state.score = 0
    st.session_state.round = 0
    start_round()


def continue_after_win() -> None:
    """Move on to the next isiwombe after the player has enjoyed the win."""
    start_round()


def _finish_if_won() -> bool:
    if set(st.session_state.word).issubset(st.session_state.revealed):
        st.session_state.score += 1
        st.session_state.won = True
        st.toast("Unqobile! Uthole Iphuzu Elilodwa!", icon="🎉")
        st.balloons()
        return True
    return False


def use_hint() -> None:
    remaining = list(set(st.session_state.word) - st.session_state.revealed)
    if remaining:
        # Only ever reveal a single letter per press — important for short
        # (3-letter) words where two letters would give the word away.
        st.session_state.revealed.add(random.choice(remaining))
        st.session_state.hint_used = True
        _finish_if_won()


def guess(letter: str) -> None:
    if st.session_state.lost or letter in st.session_state.guessed or letter in st.session_state.revealed:
        return
    st.session_state.guessed.add(letter)
    if letter in st.session_state.word:
        st.session_state.revealed.add(letter)
        _finish_if_won()
    else:
        st.session_state.misses.append(letter)
        if len(st.session_state.misses) >= MAX_MISSES:
            st.session_state.lost = True


def _face_layer(misses: int, lost: bool) -> tuple[str, str]:
    """Build the expressive face and return (face_svg, head_group_class).

    The face is redrawn every render so the character's expression escalates
    continuously — calm and curious at first, then increasingly worried,
    frightened, and finally sorrowful — rather than jumping straight from a
    blank head to a scary one.
    """
    if misses < 1 and not lost:
        return "", ""

    level = 6 if lost else min(max(misses, 1), 5)

    # Inner brow-corners are raised from the very first level so he reads as
    # apprehensive the moment he appears on the gallows — he only ever looks
    # cheerful in the separate victory face (see _face_won below).
    eyebrows = {
        1: "<path d='M194 83 Q201 79 209 81' class='brow'/><path d='M211 81 Q219 79 226 83' class='brow'/>",
        2: "<path d='M194 82 Q201 77 209 80' class='brow'/><path d='M211 80 Q219 77 226 82' class='brow'/>",
        3: "<path d='M195 80 Q201 74 208 79' class='brow'/><path d='M212 79 Q219 74 225 80' class='brow'/>",
        4: "<path d='M196 79 Q202 71 209 78' class='brow'/><path d='M211 78 Q218 71 224 79' class='brow'/>",
        5: "<path d='M197 78 Q203 68 210 77' class='brow'/><path d='M210 77 Q217 68 223 78' class='brow'/>",
        6: "<path d='M196 78 Q202 73 209 81' class='brow brow-sad'/><path d='M211 81 Q218 73 224 78' class='brow brow-sad'/>",
    }[level]

    if level == 6:
        # Eyes closed, gently — a peaceful-but-sorrowful expression in death.
        eyes = (
            "<path d='M196 89 Q201 93 206 89' class='eye-closed'/>"
            "<path d='M214 89 Q219 93 224 89' class='eye-closed'/>"
        )
    else:
        eye_params = {
            1: dict(rx=4.0, ry=3.0, pr=2.2),
            2: dict(rx=4.3, ry=3.3, pr=2.0),
            3: dict(rx=4.8, ry=3.8, pr=1.7),
            4: dict(rx=5.3, ry=4.4, pr=1.4),
            5: dict(rx=5.8, ry=5.0, pr=1.1),
        }[level]

        def _one_eye(cx: float) -> str:
            cy = 89
            p = eye_params
            iris_r = p["pr"] + 1.1
            return (
                f"<ellipse cx='{cx}' cy='{cy}' rx='{p['rx']}' ry='{p['ry']}' class='sclera'/>"
                f"<circle cx='{cx}' cy='{cy}' r='{iris_r}' class='iris'/>"
                f"<circle cx='{cx}' cy='{cy}' r='{p['pr']}' class='pupil'/>"
                f"<circle cx='{cx - 0.9}' cy='{cy - 0.9}' r='0.8' class='highlight'/>"
            )

        eyes = _one_eye(201) + _one_eye(219)

    mouths = {
        # A flat, pressed mouth — corners drooping slightly — reads as
        # apprehensive rather than happy, right from the first miss.
        1: "<path d='M201 106 Q210 104 219 106' class='mouth-line mouth-worried'/>",
        2: "<path d='M201 107 Q210 103 219 107' class='mouth-line mouth-worried'/>",
        3: "<ellipse cx='210' cy='106' rx='3.4' ry='3' class='mouth-open'/>",
        4: "<ellipse cx='210' cy='107' rx='4.6' ry='4.2' class='mouth-open'/>",
        5: "<ellipse cx='210' cy='108' rx='6' ry='5.6' class='mouth-open'/><path d='M204.5 105 L215.5 105' class='teeth'/>",
        6: "<path d='M201 109 Q210 105 219 109' class='mouth-line mouth-sad'/>",
    }[level]

    nose = (
        "<path d='M210 90 Q206 97 210 100 Q213 101 210 102' class='nose'/>"
        "<ellipse cx='206.5' cy='100.5' rx='1.1' ry='0.8' class='nostril'/>"
        "<ellipse cx='213.5' cy='100.5' rx='1.1' ry='0.8' class='nostril'/>"
    )
    ears_hair = (
        "<ellipse cx='189' cy='93' rx='3' ry='6' class='skinpart'/>"
        "<ellipse cx='231' cy='93' rx='3' ry='6' class='skinpart'/>"
        "<path d='M193 76 q3.5 -6 7.5 -3.4' class='hair'/>"
        "<path d='M200 73 q3.5 -6 7.5 -3' class='hair'/>"
        "<path d='M207.3 72 q3.4 -6.2 7.4 -3' class='hair'/>"
        "<path d='M214.3 73 q3.5 -6 7.5 -3.4' class='hair'/>"
        "<path d='M221 76 q3.2 -5.6 6.8 -3' class='hair'/>"
    )

    extras = ""
    if level == 3:
        extras += "<path d='M228 78 q-2 4 0 7 q2 -1 2 -4 q0 -2 -2 -3' class='sweat'/>"
    if level == 4:
        extras += (
            "<path d='M228 78 q-2 4 0 7 q2 -1 2 -4 q0 -2 -2 -3' class='sweat'/>"
            "<path d='M190 80 q-2 4 0 7 q2 -1 2 -4 q0 -2 -2 -3' class='sweat'/>"
        )
    if level == 5:
        extras += (
            "<path d='M228 76 q-2 5 0 9 q2 -1 2 -5 q0 -2 -2 -4' class='sweat sweat-fast'/>"
            "<path d='M190 78 q-2 5 0 9 q2 -1 2 -5 q0 -2 -2 -4' class='sweat sweat-fast'/>"
            "<path d='M210 68 q-1.5 4 0 6 q1.5 -1 1.5 -3 q0 -1.5 -1.5 -3' class='sweat sweat-fast'/>"
        )
    if level == 6:
        # A single quiet tear — understated, not graphic.
        extras += "<path d='M199 92 q-1.8 4 0 7 q1.8 -1 1.8 -4 q0 -1.5 -1.8 -3' class='tear-drop'/>"

    face_svg = f"{ears_hair}{nose}{eyebrows}{eyes}{mouths}{extras}"

    head_extra_class = ""
    if lost:
        head_extra_class = "head-droop"
    elif level == 4:
        head_extra_class = "tremble-soft"
    elif level == 5:
        head_extra_class = "tremble"

    return face_svg, head_extra_class


def _face_won() -> str:
    """The only place a smile is drawn — shown once the word is solved."""
    eyebrows = "<path d='M195 80 Q201 78 208 80' class='brow'/><path d='M212 80 Q219 78 225 80' class='brow'/>"
    eyes = (
        "<ellipse cx='201' cy='89' rx='4.2' ry='3.4' class='sclera'/>"
        "<circle cx='201' cy='89' r='2.4' class='iris'/><circle cx='201' cy='89' r='1.3' class='pupil'/>"
        "<circle cx='200.1' cy='88.1' r='0.8' class='highlight'/>"
        "<ellipse cx='219' cy='89' rx='4.2' ry='3.4' class='sclera'/>"
        "<circle cx='219' cy='89' r='2.4' class='iris'/><circle cx='219' cy='89' r='1.3' class='pupil'/>"
        "<circle cx='218.1' cy='88.1' r='0.8' class='highlight'/>"
    )
    nose = (
        "<path d='M210 90 Q206 97 210 100 Q213 101 210 102' class='nose'/>"
        "<ellipse cx='206.5' cy='100.5' rx='1.1' ry='0.8' class='nostril'/>"
        "<ellipse cx='213.5' cy='100.5' rx='1.1' ry='0.8' class='nostril'/>"
    )
    mouth = "<path d='M199 104 Q210 112 221 104' class='mouth-open mouth-smile'/><path d='M203 105.5 L217 105.5' class='teeth'/>"
    blush = "<ellipse cx='198' cy='98' rx='3' ry='2' class='blush'/><ellipse cx='222' cy='98' rx='3' ry='2' class='blush'/>"
    ears_hair = (
        "<ellipse cx='189' cy='93' rx='3' ry='6' class='skinpart'/>"
        "<ellipse cx='231' cy='93' rx='3' ry='6' class='skinpart'/>"
        "<path d='M193 76 q3.5 -6 7.5 -3.4' class='hair'/><path d='M200 73 q3.5 -6 7.5 -3' class='hair'/>"
        "<path d='M207.3 72 q3.4 -6.2 7.4 -3' class='hair'/><path d='M214.3 73 q3.5 -6 7.5 -3.4' class='hair'/>"
        "<path d='M221 76 q3.2 -5.6 6.8 -3' class='hair'/>"
    )
    return f"{ears_hair}{nose}{eyebrows}{eyes}{mouth}{blush}"


def gallows_svg(misses: int, lost: bool, won: bool = False) -> str:
    # Inline SVG keeps the illustration embedded in this single Python file.
    show_body = won or misses >= 1
    face_svg, head_extra_class = (_face_won(), "") if won else _face_layer(misses, lost)

    head = "<circle cx='210' cy='93' r='21' class='part'/>" if show_body else ""
    # Clothing — a collared shirt on the torso and sleeves on the arms, dark
    # trousers and shoes on the legs — dressed as someone would be for the
    # gallows, rather than a bare stick figure.
    body = (
        "<path d='M210 114 L210 174' class='shirt-body'/>"
        "<path d='M199 116 L210 128 L221 116' class='collar'/>"
        "<path d='M197 168 L223 168' class='belt'/>"
        if (won or misses >= 2) else ""
    )
    arms = (
        "<path d='M210 130 L178 154 M210 130 L242 154' class='shirt-arm'/>"
        "<circle cx='178' cy='154' r='5' class='hand'/><circle cx='242' cy='154' r='5' class='hand'/>"
        if (won or misses >= 3) else ""
    )
    legs = (
        "<path d='M210 174 L183 213 M210 174 L237 213' class='pants'/>"
        "<ellipse cx='183' cy='217' rx='7.5' ry='4' class='shoe'/>"
        "<ellipse cx='237' cy='217' rx='7.5' ry='4' class='shoe'/>"
        if (won or misses >= 4) else ""
    )
    head_group = f"<g class='head-group {head_extra_class}'>{head}{face_svg}</g>" if show_body else ""

    state = "victory" if won else ("lost" if lost else ("danger" if misses >= 5 else ""))
    return f"""<div class='gallows-wrap'><svg viewBox='0 0 310 250' width='100%' height='100%'
    preserveAspectRatio='xMidYMid meet' role='img' aria-label='isifaniso somuntu esigodlweni'>
    <style>
      .wood {{stroke:#55341f;stroke-width:9;stroke-linecap:round;fill:none}}
      .rope {{stroke:#d8c38d;stroke-width:4;fill:none}}
      .part {{stroke:#5c3a22;stroke-width:6;stroke-linecap:round;fill:#8a5a34}}
      .skinpart {{fill:#8a5a34;stroke:#5c3a22;stroke-width:1.2}}
      .hair {{stroke:#15100c;stroke-width:3.4;stroke-linecap:round;fill:none}}
      .nose {{stroke:#5c3a22;stroke-width:1.6;stroke-linecap:round;fill:none}}
      .nostril {{fill:#4a2e1a;opacity:.55}}
      .brow {{stroke:#15100c;stroke-width:2.6;stroke-linecap:round;fill:none}}
      .brow-sad {{stroke:#15100c}}
      .sclera {{fill:#fdf8ef;stroke:#5c3a22;stroke-width:1.1}}
      .iris {{fill:#3a2415}} .pupil {{fill:#0e0b09}} .highlight {{fill:#fff}}
      .eye-closed {{stroke:#15100c;stroke-width:2.2;stroke-linecap:round;fill:none}}
      .mouth-line {{stroke:#4a2419;stroke-width:2.2;stroke-linecap:round;fill:none}}
      .mouth-worried {{stroke:#3f2016}}
      .mouth-sad {{stroke:#3f2016}}
      .mouth-open {{fill:#5c231a;stroke:#2c1a12;stroke-width:1.3}}
      .mouth-smile {{fill:#6e2c20}}
      .teeth {{stroke:#fff;stroke-width:1.6;stroke-linecap:round}}
      .blush {{fill:#c76a4f;opacity:.45}}
      .sweat {{fill:#8fd0ea;opacity:.9}}
      .sweat-fast {{animation:drip 1s ease-in infinite}}
      .tear-drop {{fill:#6fc1e6;opacity:.95;animation:drip 2.2s ease-in infinite}}
      @keyframes drip {{0%{{opacity:0;transform:translateY(0)}}20%{{opacity:1}}100%{{opacity:0;transform:translateY(6px)}}}}
      .shirt-body {{stroke:#3b587a;stroke-width:15;stroke-linecap:round;fill:none}}
      .shirt-arm {{stroke:#3b587a;stroke-width:10;stroke-linecap:round;fill:none}}
      .collar {{stroke:#f2ede2;stroke-width:2.6;stroke-linecap:round;fill:none}}
      .belt {{stroke:#241f1a;stroke-width:5;stroke-linecap:round}}
      .hand {{fill:#8a5a34;stroke:#5c3a22;stroke-width:1}}
      .pants {{stroke:#2b2b2e;stroke-width:12;stroke-linecap:round;fill:none}}
      .shoe {{fill:#1a1512;stroke:#000;stroke-width:1}}
      .person {{transform-origin:210px 71px}}
      .lost {{animation:swing 1.6s ease-in-out infinite alternate}}
      .danger {{animation:wobble .4s ease-in-out infinite alternate}}
      .victory {{animation:bounce 1s ease-in-out infinite alternate}}
      @keyframes swing {{to {{transform:rotate(16deg)}}}}
      @keyframes wobble {{to {{transform:rotate(-2deg)}}}}
      @keyframes bounce {{to {{transform:translateY(-4px)}}}}
      .head-group {{transform-origin:210px 114px}}
      .head-droop {{transform:rotate(9deg)}}
      .tremble-soft {{animation:tremble-soft .18s linear infinite}}
      .tremble {{animation:tremble .12s linear infinite}}
      @keyframes tremble-soft {{0%,100%{{transform:translate(0,0)}}25%{{transform:translate(.6px,-.4px)}}50%{{transform:translate(-.6px,.4px)}}75%{{transform:translate(.5px,.3px)}}}}
      @keyframes tremble {{0%,100%{{transform:translate(0,0)}}25%{{transform:translate(1.3px,-.9px)}}50%{{transform:translate(-1.3px,1px)}}75%{{transform:translate(1.1px,.7px)}}}}
    </style>
    <path d='M36 230 H272 M73 230 V24 H211 M73 55 L112 24' class='wood'/>
    <path d='M210 24 V72' class='rope'/><path d='M202 73 Q210 65 218 73' class='rope'/>
    <g class='person {state}'>{body}{arms}{legs}{head_group}</g>
    </svg></div>"""


if "word" not in st.session_state:
    new_game()

with st.sidebar:
    st.markdown("### 👥 Umlobi wohlelo")
    st.info(
        "**Lolu hlelo lwakhiwe ngu:**\n\n"
        "🎓 **Mthuli Buthelezi**\n\n"
        "🎓 **Ubuchwepheshe Boluntu**\n\n"
        "**ubuchwephesheboluntu@gmail.com**"
    )

st.markdown("""<style>
  .stApp {background: radial-gradient(circle at top left,#fff8df,#eef6ef 52%,#d8ebe2); color:#17312c}
  .hero {text-align:center; margin:.2rem 0 1rem}.hero h1 {font-size:2.55rem;margin:0;color:#184d43}.hero p{margin:.15rem;color:#4a655d}
  .card {background:rgba(255,255,255,.82);border:1px solid #d5e3d9;border-radius:18px;padding:1.1rem 1.35rem;box-shadow:0 7px 26px #24443314}
  .word {font-size:clamp(1.7rem,5vw,3.5rem);font-weight:800;letter-spacing:.22em;text-align:center;color:#184d43;margin:.7rem 0 1rem}
  .stat {text-align:center;background:#184d43;color:white;border-radius:14px;padding:.6rem}.stat b{font-size:1.55rem;display:block}
  .keyboard button {border-radius:9px!important;font-weight:700!important}
  .gallows-wrap {max-width:320px;margin:0 auto;aspect-ratio:310/250}
  .gallows-wrap svg {display:block}
</style>""", unsafe_allow_html=True)
st.markdown("<div class='hero'><h1>🪢 Sindisa Indoda, Ingalengi!</h1><p>Umdlalo Wokufunda Ngamagama Olimi LwesiZulu</p></div>", unsafe_allow_html=True)

misses = len(st.session_state.misses)
won = st.session_state.won
left, right = st.columns([1, 1.35], gap="large")
with left:
    st.markdown("<div class='card'>", unsafe_allow_html=True)
    st.markdown(gallows_svg(misses, st.session_state.lost, won), unsafe_allow_html=True)
    if won:
        st.success(f"Uphumelele! Uyihlengile Indoda! Igama Belingu: **{st.session_state.word.upper()}**")
        if st.button("➡️ Qhubeka — Isiwombe Esilandelayo", use_container_width=True):
            continue_after_win()
            st.rerun()
    elif st.session_state.lost:
        st.error(f"Hhawu! Indoda Isiyalenga! Wehlulekile Ukuyihlenga! Igama Obekumele Ulithole Yileli: **{st.session_state.word.upper()}**")
        if st.button("▶️ Qala Esinye Isiwombe Somdlalo", use_container_width=True):
            retry_round()
            st.rerun()
    else:
        st.caption(f"amaphutha: {misses}/{MAX_MISSES} — imizamo esisele: {MAX_MISSES - misses}")
    st.markdown("</div>", unsafe_allow_html=True)

with right:
    s1, s2, s3 = st.columns(3)
    s1.markdown(f"<div class='stat'><small>Amaphuzu</small><b>{st.session_state.score}</b></div>", unsafe_allow_html=True)
    s2.markdown(f"<div class='stat'><small>Isiwombe</small><b>{st.session_state.round}</b></div>", unsafe_allow_html=True)
    s3.markdown(f"<div class='stat'><small>Amathuba</small><b>{MAX_MISSES-misses}</b></div>", unsafe_allow_html=True)
    st.markdown("<div class='card'>", unsafe_allow_html=True)
    displayed = " ".join(letter.upper() if letter in st.session_state.revealed else "_" for letter in st.session_state.word)
    st.markdown(f"<div class='word'>{displayed}</div>", unsafe_allow_html=True)
    st.info("💡 **Umkhondo wezinhlamvu zegama:** Cabanga ngokuhluza umqondo ukuba yiziphi izinhlamvu zamagama ezidingekayo lapha, nanokuba yiliphi igama elidingekayo.")
    if not st.session_state.lost and not won:
        hint_disabled = st.session_state.hint_used or not (set(st.session_state.word) - st.session_state.revealed)
        if st.button("💡 veza olunye uhlamvu lwegama", disabled=hint_disabled):
            use_hint()
            st.rerun()
        st.markdown("<div class='keyboard'>", unsafe_allow_html=True)
        for row in (ALPHABET[:9], ALPHABET[9:18], ALPHABET[18:]):
            cols = st.columns(len(row))
            for col, letter in zip(cols, row):
                unavailable = letter in st.session_state.guessed or letter in st.session_state.revealed
                if col.button(letter.upper(), key=f"letter_{letter}", disabled=unavailable, use_container_width=True):
                    guess(letter)
                    st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)
    if st.session_state.misses:
        st.caption("izinhlamvu zegama esezingasekho kuleli gama elidingakalayo: " + " · ".join(letter.upper() for letter in st.session_state.misses))
    st.markdown("</div>", unsafe_allow_html=True)

st.divider()
if st.button("↺ Qala Omunye Umdlalo Omusha"):
    new_game()
    st.rerun()

st.markdown("---")
st.markdown(
    """
    <div style='text-align: center; color: #666;'>
        <p><strong>🔬 Uhlelo LwesiZulu Lokufunda Ngokwakheka Kwamagama Olimi LwesiZulu</strong></p>
        <p><em>Uhlelo Lwesizindalwazi Lokucwaninga kanye Nokufunda Ulimi LwesiZulu</em></p>
    </div>
    """,
    unsafe_allow_html=True,
)
