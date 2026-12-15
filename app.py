import csv
import html
import io
import json
import re
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional

import requests
import streamlit as st
from openai import OpenAI

st.set_page_config(
    page_title="СПИН ИИ-тренажёр | Десмивен и Гиадеваль",
    page_icon="🩺",
    layout="wide",
    initial_sidebar_state="expanded",
)

DEFAULT_MODEL = str(st.secrets.get("OPENROUTER_MODEL", "google/gemini-2.5-flash"))
DOCTOR_DIFFICULTY = "Доброжелательный"
LOCAL_TZ = timezone(timedelta(hours=5))

# --- АДАПТИВНЫЙ ДИЗАЙН (ТЁМНАЯ И СВЕТЛАЯ ТЕМА + МОБИЛЬНЫЕ) ---
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
}
.block-container {
    padding-top: 1.25rem;
    padding-bottom: 5rem;
    max-width: 1080px;
}

button[kind="primary"],
div[data-testid="stFormSubmitButton"] > button {
    background-color: #0F766E !important;
    border-color: #0F766E !important;
    color: #FFFFFF !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
}
button[kind="primary"]:hover,
div[data-testid="stFormSubmitButton"] > button:hover {
    background-color: #0D9488 !important;
    border-color: #0D9488 !important;
}

.login-header {
    background: var(--secondary-background-color);
    border: 1px solid rgba(148, 163, 184, 0.22);
    border-radius: 16px;
    padding: 1.4rem 1.5rem;
    margin-top: 1rem;
    margin-bottom: 0.85rem;
}
.login-badge {
    display: inline-block;
    background: rgba(20, 184, 166, 0.16);
    color: #2DD4BF;
    font-size: 0.78rem;
    font-weight: 600;
    padding: 0.25rem 0.75rem;
    border-radius: 999px;
    margin-bottom: 0.7rem;
}
.login-header h2 {
    margin: 0 0 0.4rem 0;
    font-size: 1.45rem;
    font-weight: 700;
    color: var(--text-color) !important;
}
.login-header p {
    margin: 0;
    font-size: 0.92rem;
    line-height: 1.45;
    color: var(--text-color);
    opacity: 0.75;
}

.visit-hero {
    background: linear-gradient(135deg, #0F766E 0%, #115E59 100%);
    color: #FFFFFF;
    padding: 1.2rem 1.4rem;
    border-radius: 16px;
    margin-bottom: 0.9rem;
}
.visit-hero h2 {
    margin: 0 0 0.3rem 0;
    font-size: 1.25rem;
    font-weight: 700;
    color: #FFFFFF !important;
}
.visit-hero p {
    margin: 0;
    font-size: 0.9rem;
    color: rgba(255, 255, 255, 0.88);
}
.meta-pills {
    display: flex;
    flex-wrap: wrap;
    gap: 0.45rem;
    margin-top: 0.75rem;
}
.meta-pill {
    background: rgba(255, 255, 255, 0.16);
    border: 1px solid rgba(255, 255, 255, 0.24);
    color: #FFFFFF;
    padding: 0.25rem 0.65rem;
    border-radius: 999px;
    font-size: 0.78rem;
    font-weight: 500;
}

.spin-bar {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 0.55rem;
    margin-bottom: 1rem;
}
.spin-step {
    background: var(--secondary-background-color);
    border: 1px solid rgba(148, 163, 184, 0.22);
    border-radius: 12px;
    padding: 0.55rem 0.5rem;
    text-align: center;
}
.spin-step .letter {
    display: inline-block;
    width: 24px;
    height: 24px;
    line-height: 24px;
    border-radius: 999px;
    background: rgba(20, 184, 166, 0.18);
    color: #14B8A6;
    font-weight: 700;
    font-size: 0.8rem;
    margin-bottom: 0.2rem;
}
.spin-step .label {
    display: block;
    font-size: 0.76rem;
    color: var(--text-color);
    opacity: 0.8;
    font-weight: 500;
}

.score-grid {
    display: grid;
    grid-template-columns: repeat(5, 1fr);
    gap: 0.55rem;
    margin: 0.8rem 0 1.1rem 0;
}
.score-card {
    background: var(--secondary-background-color);
    border: 1px solid rgba(148, 163, 184, 0.22);
    border-radius: 12px;
    padding: 0.7rem 0.4rem;
    text-align: center;
}
.score-card .val {
    font-size: 1.35rem;
    font-weight: 700;
    color: #14B8A6;
}
.score-card .lbl {
    font-size: 0.74rem;
    color: var(--text-color);
    opacity: 0.75;
    margin-top: 0.15rem;
}
.coach-box {
    background: rgba(20, 184, 166, 0.12);
    border: 1px solid rgba(20, 184, 166, 0.35);
    border-radius: 14px;
    padding: 0.95rem 1.1rem;
    margin-bottom: 0.9rem;
    color: var(--text-color);
}
.msg-mp {
    background: rgba(20, 184, 166, 0.1);
    border-left: 3px solid #14B8A6;
    padding: 0.55rem 0.85rem;
    border-radius: 0 10px 10px 0;
    margin-bottom: 0.45rem;
    color: var(--text-color);
}
.msg-doc {
    background: var(--secondary-background-color);
    border-left: 3px solid rgba(148, 163, 184, 0.5);
    padding: 0.55rem 0.85rem;
    border-radius: 0 10px 10px 0;
    margin-bottom: 0.45rem;
    color: var(--text-color);
}

@media (max-width: 640px) {
    .spin-bar { grid-template-columns: repeat(2, 1fr); }
    .score-grid { grid-template-columns: repeat(3, 1fr); }
}
</style>
""",
    unsafe_allow_html=True,
)


# --- БАЗА СПИН-СЦЕНАРИЕВ (ДЕСМИВЕН И ГИАДЕВАЛЬ) ---
@dataclass(frozen=True)
class SpinScenario:
    id: str
    drug: str
    title: str
    specialty: str
    doctor_name: str
    competitor: str
    indication: str
    situation_q: str
    problem_context: str
    problem_q: str
    implication_q: List[str]
    need_payoff_q: str
    key_arguments: List[str] = field(default_factory=list)


SCENARIOS: List[SpinScenario] = [
    SpinScenario(
        id="desmiven_hzv",
        drug="Десмивен",
        title="ХЗВ — врач назначает Детралекс",
        specialty="Флеболог / Хирург / Терапевт",
        doctor_name="Асель Аскаровна",
        competitor="Детралекс",
        indication="Хронические заболевания вен (ХЗВ)",
        situation_q="Какие препараты на основе диосмина вы назначаете при хронических заболеваниях вен (ХЗВ)?",
        problem_context=(
            "Флеботропные препараты на основе диосмина занимают ключевое место в консервативной терапии ХЗВ: "
            "диосмин повышает тонус венозных стенок, укрепляет капилляры, улучшает отток лимфы и уменьшает отёчность. "
            "Без своевременного лечения ХЗВ приводит к тромбозам, венозным язвам, снижению качества жизни и инвалидизации. "
            "Курс лечения Детралексом предполагает высокие финансовые затраты для пациента."
        ),
        problem_q="Если пациент не проходит полный курс своевременного лечения из-за цены препарата, какие последствия его ожидают?",
        implication_q=[
            "А какие риски ожидают пациента при развитии тромбозов? (ТЭЛА, инфаркты, инсульты, потеря конечностей)"
        ],
        need_payoff_q=(
            "Вы бы рекомендовали препарат с содержанием Диосмина 1000 мг европейского качества, "
            "курс лечения которого доступнее по стоимости, чтобы пациент не прерывал терапию и риск тяжёлых осложнений свёлся к минимуму?"
        ),
        key_arguments=[
            "Высокая стоимость курса Детралекса ведёт к прерыванию терапии",
            "Последствия незавершённого курса: тромбозы, венозные язвы, ТЭЛА, инфаркт, инсульт, потеря конечностей",
            "Десмивен: Диосмин 1000 мг, европейское качество, более доступный курс лечения",
        ],
    ),
    SpinScenario(
        id="desmiven_hemorrhoids",
        drug="Десмивен",
        title="Геморрой — врач назначает Детралекс",
        specialty="Проктолог / Хирург / Терапевт",
        doctor_name="Асель Аскаровна",
        competitor="Детралекс",
        indication="Острый и хронический геморрой",
        situation_q="Какие препараты на основе диосмина вы рекомендуете в комплексной терапии при геморрое?",
        problem_context=(
            "Диосмин уменьшает отёк при остром и хроническом геморрое, снимает боль, повышает лимфоотток и тонус вен. "
            "Курс лечения Детралексом требует значительных финансовых затрат, из-за чего пациенты могут прерывать курс."
        ),
        problem_q="Если пациент не проходит полный курс своевременного лечения из-за цены препарата, какие последствия его ожидают?",
        implication_q=[
            "Как сохранение боли, отёка и крови при дефекации отразится на качестве жизни пациента?",
            "Боль и страх перед дефекацией усугубляют запоры — к каким осложнениям это может привести? (кровотечения, анальные трещины)",
        ],
        need_payoff_q=(
            "Вы бы рекомендовали препарат с содержанием Диосмина 1000 мг европейского качества с более доступной стоимостью курса, "
            "чтобы пациент завершил терапию и свёл к минимуму риск кровотечений и анальных трещин?"
        ),
        key_arguments=[
            "Высокая цена курса -> прерывание лечения -> сохраняются боль, отёк, кровь",
            "Страх дефекации -> запоры -> геморроидальные кровотечения и анальные трещины",
            "Десмивен: Диосмин 1000 мг, европейское качество, доступная стоимость курса",
        ],
    ),
    SpinScenario(
        id="giadeval_terzhinan",
        drug="Гиадеваль",
        title="Вагиниты/кольпиты — врач рекомендует Тержинан",
        specialty="Акушер-гинеколог",
        doctor_name="Асель Аскаровна",
        competitor="Тержинан",
        indication="Инфекционно-воспалительные заболевания (вагиниты, кольпиты)",
        situation_q="Какие вагинальные свечи вы рекомендуете для лечения инфекционно-воспалительных заболеваний женской половой сферы (вагинитов, кольпитов)?",
        problem_context=(
            "Комбинированный препарат с антибиотиками, противогрибковыми компонентами и глюкокортикостероидом "
            "действует неизбирательно: уничтожает не только патогенную, но и полезную флору, нарушая микробиоценоз и защитный барьер."
        ),
        problem_q="Какие симптомы наблюдаются у пациенток при нарушении микрофлоры влагалища?",
        implication_q=[
            "Зуд, жжение и выделения — это повторные обращения и хронизация воспаления. К каким последствиям это может привести? (аднексит, сальпингит)"
        ],
        need_payoff_q=(
            "Если бы у вас был препарат, который после основного курса лечения восстанавливает микрофлору влагалища "
            "и снижает риск хронических заболеваний органов малого таза, вы бы включили его в схему?"
        ),
        key_arguments=[
            "Тержинан (антибиотик + противогрибковое + ГКС) нарушает полезную микрофлору и защитный барьер",
            "Последствия: зуд, жжение, выделения -> повторные визиты -> хронизация, аднексит, сальпингит",
            "Гиадеваль восстанавливает слизистую и микрофлору после основного курса терапии",
        ],
    ),
    SpinScenario(
        id="giadeval_lilaiz",
        drug="Гиадеваль",
        title="Атрофический вагинит — врач рекомендует Лилайз Роза",
        specialty="Акушер-гинеколог",
        doctor_name="Асель Аскаровна",
        competitor="Лилайз Роза",
        indication="Атрофический вагинит",
        situation_q="Какие вагинальные свечи с содержанием гиалуроновой кислоты вы рекомендуете при атрофическом вагините?",
        problem_context=(
            "При атрофическом вагините слизистая теряет влагу, истончается и становится уязвимой. "
            "Лилайз Роза содержит только 5 мг гиалуроновой кислоты, поэтому увлажнение и восстановление защитного барьера идут медленно, "
            "что повышает риск присоединения вторичной бактериальной флоры."
        ),
        problem_q="Какие вторичные бактериальные инфекции могут присоединиться при медленном восстановлении защитного барьера?",
        implication_q=[
            "Кольпиты и вагиниты ведут к повторным обращениям и хронизации. К каким воспалительным процессам малого таза это может привести? (аднексит, сальпингит)"
        ],
        need_payoff_q=(
            "Если бы у вас был препарат с концентрацией гиалуроновой кислоты в 2 раза выше — 10 мг, "
            "полноценно увлажняющий слизистую и снижающий риск хронических заболеваний малого таза, вы бы рекомендовали его?"
        ),
        key_arguments=[
            "Лилайз Роза содержит лишь 5 мг гиалуроновой кислоты -> медленное восстановление барьера",
            "Риск вторичных инфекций (кольпит, вагинит) -> хронизация -> аднексит, сальпингит",
            "Гиадеваль содержит 10 мг гиалуроновой кислоты (в 2 раза больше) для полноценного увлажнения",
        ],
    ),
    SpinScenario(
        id="giadeval_hexicon",
        drug="Гиадеваль",
        title="Кольпиты — врач рекомендует Гексикон",
        specialty="Акушер-гинеколог",
        doctor_name="Асель Аскаровна",
        competitor="Гексикон",
        indication="Воспалительные заболевания слизистой влагалища (кольпиты)",
        situation_q="Какие вагинальные свечи вы рекомендуете при воспалительных заболеваниях слизистой влагалища (кольпиты)?",
        problem_context=(
            "Гексикон содержит хлоргексидин и вспомогательное вещество макрогол. Макрогол обладает осмотическим эффектом — "
            "притягивает жидкость из клеток воспалённой слизистой, вызывая обильные выделения, сухость и нарушение барьерной функции."
        ),
        problem_q="Какие состояния могут наблюдаться при нарушении барьерной функции и сухости влагалища?",
        implication_q=[
            "Согласитесь, получается замкнутый круг с рецидивами кольпита и вагинита — не та цель, которую вы ставили перед началом лечения?"
        ],
        need_payoff_q=(
            "Вы бы рекомендовали препарат, который после основного курса антисептиком полноценно увлажняет слизистую "
            "и снижает риск рецидива заболевания?"
        ),
        key_arguments=[
            "Макрогол в Гексиконе забирает влагу из воспалённой слизистой -> сухость и ослабление барьера",
            "Последствия: замкнутый круг и рецидив кольпита/вагинита",
            "Гиадеваль после курса антисептика увлажняет слизистую и снижает риск рецидива",
        ],
    ),
    SpinScenario(
        id="giadeval_estriol",
        drug="Гиадеваль",
        title="Постменопауза — врач рекомендует Эстриол / Овестин",
        specialty="Акушер-гинеколог",
        doctor_name="Асель Аскаровна",
        competitor="Эстриол / Эстринорм / Овестин",
        indication="Атрофический кольпит в постменопаузе",
        situation_q="Какие гормональные вагинальные свечи вы рекомендуете при атрофии влагалища в период постменопаузы?",
        problem_context=(
            "Эстриол восстанавливает эпителий и эластичность, но облегчение наступает лишь через 2–3 недели. "
            "В первые дни слизистая остаётся истончённой, сухой, с микротрещинами, и дискомфорт может даже усиливаться."
        ),
        problem_q="К каким симптомам приводит сохранение сухости и микротрещин в первые 2–3 недели гормонотерапии?",
        implication_q=[
            "К каким вторичным инфекциям или осложнениям приводит сохранение сухости и микротрещин в первые 2–3 недели на фоне Эстриола?"
        ],
        need_payoff_q=(
            "Если бы у вас был препарат с гиалуроновой кислотой 10 мг, который с первых дней гормонотерапии увлажняет слизистую, "
            "убирает зуд и жжение и снижает риск вторичных инфекций, вы бы включили его в схему?"
        ),
        key_arguments=[
            "Эффект Эстриола наступает через 2–3 недели; в первые дни дискомфорт и сухость сохраняются",
            "Симптомы (зуд, жжение, выделения) и риск вторичных инфекций (кольпит, вагинит)",
            "Гиадеваль (гиалуроновая кислота 10 мг) защищает и увлажняет слизистую с первых дней ГТ",
        ],
    ),
]


# --- ПРОМПТЫ ---
def build_doctor_prompt(scenario: SpinScenario) -> str:
    return f"""Ты играешь роль реального практикующего врача на визите медицинского представителя в Казахстане.

ПРОФИЛЬ ВРАЧА:
- Имя и отчество: {scenario.doctor_name}
- Специальность: {scenario.specialty}
- Тема визита: {scenario.indication}
- Препарат, который ты обычно назначаешь сейчас: {scenario.competitor}
- Характер: доброжелательная и открытая к диалогу, спокойно отвечаешь на вопросы медпредставителя, но придерживаешься своего привычного препарата, пока не услышишь веские клинические аргументы.

КЛИНИЧЕСКИЙ КОНТЕКСТ (ты знаешь медицину, но НЕ выкладываешь проблемы сама, пока медпред не задаст правильный вопрос):
{scenario.problem_context}

СТРОГИЕ ПРАВИЛА:
1. Отвечай ТОЛЬКО от первого лица, живым естественным русским языком врача на приёме.
2. Длина ответа: строго 1–3 коротких предложения. Без списков, заголовков и лекций.
3. НИКОГДА не выходи из роли и не упоминай слова «СПИН», «сценарий» или «ИИ».
4. Если медпред спрашивает, что ты назначаешь сейчас — назови «{scenario.competitor}».
5. Если медпред сразу начинает рекламировать «{scenario.drug}» без вопросов о проблемах и последствиях — вежливо скажи, что привыкла к «{scenario.competitor}» и пока не видишь причины менять схему.
6. Если медпред задаёт точный Проблемный или Усугубляющий вопрос — кратко и по-врачебному подтверди клинический риск или жалобы пациентов.
7. Если медпред грамотно провёл тебя через проблему, последствия и задал вопрос о выгоде решения — прояви интерес и согласись рассмотреть «{scenario.drug}».
"""


def build_coach_prompt(scenario: SpinScenario, transcript_text: str) -> str:
    implications = "\n".join(f"- {q}" for q in scenario.implication_q)
    args = "\n".join(f"- {a}" for a in scenario.key_arguments)
    return f"""Ты — опытный руководитель внешней службы и бизнес-тренер по медицинским продажам (методика СПИН).
Объективно и строго оцени диалог медпредставителя с врачом ({scenario.doctor_name}) по препарату «{scenario.drug}» (конкурент: {scenario.competitor}).

ЭТАЛОННЫЙ СПИН ДЛЯ ЭТОГО СЦЕНАРИЯ:
- S (Ситуационный): {scenario.situation_q}
- Клиническая проблема: {scenario.problem_context}
- P (Проблемный): {scenario.problem_q}
- I (Извлекающий / усугубляющий):
{implications}
- N (Направляющий о выгоде): {scenario.need_payoff_q}
- Ключевые аргументы:
{args}

ДИАЛОГ:
{transcript_text}

Если этап СПИН вообще не был задан — ставь 0–2 балла. Не завышай оценки за пустые реплики.
Верни СТРОГО валидный JSON без markdown-обёртки и лишнего текста:
{{
  "overall_score": <целое 1-10>,
  "scores": {{"S": <0-10>, "P": <0-10>, "I": <0-10>, "N": <0-10>, "clinical": <0-10>}},
  "verdict": "<1-2 предложения: главный итог визита>",
  "strengths": ["<сильная сторона 1>", "<сильная сторона 2>"],
  "missed_points": ["<что упущено 1>", "<что упущено 2>"],
  "better_phrases": ["<конкретная сильная формулировка 1>", "<формулировка 2>"]
}}
"""


# --- OPENROUTER И JSONBIN ---
def get_ai_client() -> OpenAI:
    api_key = st.secrets.get("OPENROUTER_API_KEY", "")
    if not api_key or "ваш_ключ" in api_key:
        st.error("Добавьте OPENROUTER_API_KEY в Streamlit Cloud → Settings → Secrets.")
        st.stop()
    return OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=api_key,
        default_headers={"HTTP-Referer": "https://streamlit.app", "X-Title": "MedRep SPIN Trainer"},
    )


def get_jsonbin_config() -> Optional[Dict[str, str]]:
    try:
        bin_id = str(st.secrets.get("JSONBIN_BIN_ID", "")).strip()
        api_key = str(st.secrets.get("JSONBIN_API_KEY", "")).strip()
        if not bin_id or not api_key or "твой_" in bin_id or "твой_" in api_key:
            return None
        return {
            "url": f"https://api.jsonbin.io/v3/b/{bin_id}",
            "api_key": api_key,
        }
    except Exception:
        return None


def _jsonbin_headers(api_key: str) -> Dict[str, str]:
    return {
        "X-Master-Key": api_key,
        "Content-Type": "application/json",
    }


def load_sessions() -> List[Dict[str, Any]]:
    cfg = get_jsonbin_config()
    if cfg is None:
        return []
    res = requests.get(
        f"{cfg['url']}/latest",
        headers=_jsonbin_headers(cfg["api_key"]),
        timeout=15,
    )
    res.raise_for_status()
    record = res.json().get("record", {})
    if isinstance(record, dict):
        rows = record.get("results") or record.get("sessions") or []
    elif isinstance(record, list):
        rows = record
    else:
        rows = []
    if not isinstance(rows, list):
        return []
    return sorted(rows, key=lambda r: str(r.get("created_at", "")), reverse=True)


def write_sessions(rows: List[Dict[str, Any]]) -> None:
    cfg = get_jsonbin_config()
    if cfg is None:
        raise RuntimeError("JSONBin не настроен в Secrets.")
    res = requests.put(
        cfg["url"],
        json={"results": rows},
        headers=_jsonbin_headers(cfg["api_key"]),
        timeout=15,
    )
    res.raise_for_status()


def save_session(
    rep_name: str, scenario: SpinScenario, model: str, messages: List[Dict], ev: Dict[str, Any]
) -> bool:
    if get_jsonbin_config() is None:
        return False
    sc = ev.get("scores", {})
    new_row = {
        "id": str(uuid.uuid4()),
        "created_at": datetime.now(LOCAL_TZ).strftime("%Y-%m-%d %H:%M"),
        "rep_name": rep_name.strip() or "Без имени",
        "drug": scenario.drug,
        "scenario_title": scenario.title,
        "difficulty": DOCTOR_DIFFICULTY,
        "model_used": model,
        "overall_score": int(ev.get("overall_score", 0)),
        "score_s": int(sc.get("S", 0)),
        "score_p": int(sc.get("P", 0)),
        "score_i": int(sc.get("I", 0)),
        "score_n": int(sc.get("N", 0)),
        "score_clinical": int(sc.get("clinical", 0)),
        "verdict": ev.get("verdict", ""),
        "feedback_json": ev,
        "transcript": messages,
    }
    try:
        rows = load_sessions()
        rows.insert(0, new_row)
        write_sessions(rows)
        return True
    except Exception as exc:
        st.warning(f"Не удалось сохранить в JSONBin: {exc}")
        return False


def delete_session(session_id: Any) -> bool:
    if get_jsonbin_config() is None:
        return False
    try:
        rows = load_sessions()
        updated = [r for r in rows if str(r.get("id")) != str(session_id)]
        write_sessions(updated)
        return True
    except Exception as exc:
        st.error(f"Не удалось удалить запись: {exc}")
        return False


def parse_json_safe(raw: str) -> Dict:
    cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw.strip())
    match = re.search(r"\{.*\}", cleaned, re.DOTALL)
    return json.loads(match.group(0) if match else cleaned)


def reset_dialog(scenario: SpinScenario) -> None:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": "Здравствуйте! Проходите, присаживайтесь. Слушаю вас.",
        }
    ]
    st.session_state.evaluation = None
    st.session_state.active_scenario_id = scenario.id


def score_badge(score: int) -> str:
    if score >= 8:
        return f"🟢 {score}/10"
    if score >= 5:
        return f"🟡 {score}/10"
    return f"🔴 {score}/10"


# --- ЭКРАН ВХОДА ПО ПАРОЛЮ ---
def render_login() -> None:
    app_pw = str(st.secrets.get("APP_PASSWORD", "seltfar2026"))
    admin_pw = str(st.secrets.get("ADMIN_PASSWORD", "admin2026"))

    _, center, _ = st.columns([1, 1.4, 1])
    with center:
        st.markdown(
            """
            <div class="login-header">
                <span class="login-badge">🩺 СПИН ИИ-Тренажёр</span>
                <h2>Вход для сотрудников</h2>
                <p>Введите ваше имя и пароль доступа к тренажёру (или пароль администратора для просмотра отчётов).</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        with st.form("login_form"):
            name_input = st.text_input("Имя и фамилия", placeholder="Например: Айгерим Нурланова")
            pw_input = st.text_input("Пароль", type="password", placeholder="Введите пароль")
            submitted = st.form_submit_button("Войти", type="primary", use_container_width=True)

            if submitted:
                if pw_input == admin_pw:
                    st.session_state.authenticated = True
                    st.session_state.is_admin = True
                    st.session_state.rep_name = name_input.strip() or "Администратор"
                    st.rerun()
                elif pw_input == app_pw:
                    if not name_input.strip():
                        st.error("Пожалуйста, введите ваше имя и фамилию.")
                    else:
                        st.session_state.authenticated = True
                        st.session_state.is_admin = False
                        st.session_state.rep_name = name_input.strip()
                        st.rerun()
                else:
                    st.error("Неверный пароль. Уточните актуальный пароль у руководителя.")


if not st.session_state.get("authenticated", False):
    render_login()
    st.stop()


# --- БОКОВАЯ ПАНЕЛЬ ---
with st.sidebar:
    st.markdown(f"### 👤 {st.session_state.rep_name}")
    st.caption("🔐 Режим руководителя" if st.session_state.get("is_admin") else "💼 Медпредставитель")

    page = "💬 Тренировка визита"
    if st.session_state.get("is_admin"):
        page = st.radio("Раздел", ["📊 Панель руководителя", "💬 Тренировка визита"], index=0)

    st.divider()
    st.markdown("### 🩺 Параметры визита")

    selected_drug = st.selectbox("Препарат", ["Десмивен", "Гиадеваль"])
    drug_scenarios = [s for s in SCENARIOS if s.drug == selected_drug]
    scenario_map = {s.title: s for s in drug_scenarios}
    selected_title = st.selectbox("Сценарий (конкурент)", list(scenario_map.keys()))
    scenario = scenario_map[selected_title]

    if st.button("🔄 Новый визит", use_container_width=True):
        reset_dialog(scenario)
        st.rerun()

    st.divider()
    if not st.session_state.get("is_admin"):
        with st.expander("🔐 Вход для руководителя"):
            adm_try = st.text_input("Пароль админа", type="password", key="adm_side")
            if st.button("Открыть отчёты", use_container_width=True):
                if adm_try == str(st.secrets.get("ADMIN_PASSWORD", "admin2026")):
                    st.session_state.is_admin = True
                    st.rerun()
                else:
                    st.error("Неверный пароль админа.")

    st.caption("🟢 JSONBin подключён" if get_jsonbin_config() else "🟡 JSONBin не настроен")


if "messages" not in st.session_state or st.session_state.get("active_scenario_id") != scenario.id:
    reset_dialog(scenario)


# --- ПАНЕЛЬ РУКОВОДИТЕЛЯ ---
def render_admin_panel() -> None:
    st.subheader("📊 Результаты сотрудников и история переписок")
    if get_jsonbin_config() is None:
        st.warning("Подключите JSONBin в Secrets, чтобы видеть историю сотрудников.")
        return

    try:
        rows = load_sessions()[:200]
    except Exception as exc:
        st.error(f"Ошибка загрузки из JSONBin: {exc}")
        return

    if not rows:
        st.info("Пока нет завершённых тренировок.")
        return

    f1, f2 = st.columns(2)
    reps = ["Все сотрудники"] + sorted({r.get("rep_name", "Без имени") for r in rows})
    drugs = ["Все препараты", "Десмивен", "Гиадеваль"]
    chosen_rep = f1.selectbox("Фильтр по сотруднику", reps)
    chosen_drug = f2.selectbox("Фильтр по препарату", drugs)

    filtered = [
        r for r in rows
        if (chosen_rep == "Все сотрудники" or r.get("rep_name") == chosen_rep)
        and (chosen_drug == "Все препараты" or r.get("drug") == chosen_drug)
    ]

    if not filtered:
        st.info("По выбранным фильтрам записей нет.")
        return

    avg_score = sum(r.get("overall_score", 0) for r in filtered) / len(filtered)
    unique_reps = len({r.get("rep_name") for r in filtered})
    m1, m2, m3 = st.columns(3)
    m1.metric("Пройдено визитов", len(filtered))
    m2.metric("Сотрудников", unique_reps)
    m3.metric("Средний балл", f"{avg_score:.1f} / 10")

    buf = io.StringIO()
    writer = csv.writer(buf, delimiter=";")
    writer.writerow(["Дата", "Сотрудник", "Препарат", "Сценарий", "Итог", "S", "P", "I", "N", "Клиника", "Вывод"])
    for r in filtered:
        writer.writerow([
            str(r.get("created_at", ""))[:16].replace("T", " "),
            r.get("rep_name", ""),
            r.get("drug", ""),
            r.get("scenario_title", ""),
            r.get("overall_score", 0),
            r.get("score_s", 0),
            r.get("score_p", 0),
            r.get("score_i", 0),
            r.get("score_n", 0),
            r.get("score_clinical", 0),
            r.get("verdict", ""),
        ])
    st.download_button(
        "⬇️ Скачать отчёт для Excel (CSV)",
        data=buf.getvalue().encode("utf-8-sig"),
        file_name="spin_results.csv",
        mime="text/csv",
    )

    st.divider()
    for idx, r in enumerate(filtered):
        row_id = r.get("id")
        dt = str(r.get("created_at", ""))[:16].replace("T", " ")
        badge = score_badge(int(r.get("overall_score", 0)))
        header = f"{badge} | {r.get('rep_name')} · {r.get('drug')} — {r.get('scenario_title')} ({dt})"
        with st.expander(header):
            st.markdown(
                f"**Баллы:** S={r.get('score_s')} · P={r.get('score_p')} · "
                f"I={r.get('score_i')} · N={r.get('score_n')} · Клиника={r.get('score_clinical')}"
            )
            st.info(f"**Вывод ИИ-тренера:** {r.get('verdict', '')}")

            fb = r.get("feedback_json") or {}
            if fb.get("missed_points"):
                st.markdown("**Упущено из СПИН:** " + "; ".join(fb["missed_points"]))

            st.markdown("#### 💬 Полная переписка визита")
            for m in r.get("transcript") or []:
                safe_text = html.escape(str(m.get("content", "")))
                if m.get("role") == "user":
                    st.markdown(f'<div class="msg-mp"><strong>💼 МП:</strong> {safe_text}</div>', unsafe_allow_html=True)
                else:
                    st.markdown(f'<div class="msg-doc"><strong>👩‍⚕️ Врач:</strong> {safe_text}</div>', unsafe_allow_html=True)

            if row_id is not None:
                st.divider()
                if st.button("🗑️ Удалить эту запись", key=f"del_{row_id}_{idx}"):
                    if delete_session(row_id):
                        st.toast("Запись удалена", icon="🗑️")
                        st.rerun()


# --- МАРШРУТИЗАЦИЯ ---
if page == "📊 Панель руководителя":
    render_admin_panel()
else:
    st.markdown(
        f"""
        <div class="visit-hero">
            <h2>Визит к врачу: {scenario.doctor_name}</h2>
            <p>{scenario.specialty} · Показание: {scenario.indication}</p>
            <div class="meta-pills">
                <span class="meta-pill">💊 Препарат: {scenario.drug}</span>
                <span class="meta-pill">⚔️ Назначает сейчас: {scenario.competitor}</span>
            </div>
        </div>
        <div class="spin-bar">
            <div class="spin-step"><span class="letter">S</span><span class="label">Ситуация</span></div>
            <div class="spin-step"><span class="letter">P</span><span class="label">Проблема</span></div>
            <div class="spin-step"><span class="letter">I</span><span class="label">Последствия</span></div>
            <div class="spin-step"><span class="letter">N</span><span class="label">Выгода решения</span></div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    for msg in st.session_state.messages:
        with st.chat_message(msg["role"], avatar="👩‍⚕️" if msg["role"] == "assistant" else "💼"):
            st.write(msg["content"])

    if sum(1 for m in st.session_state.messages if m["role"] == "user") >= 2:
        st.divider()
        if st.button("🏁 Завершить визит и получить оценку ИИ", type="primary", use_container_width=True):
            client = get_ai_client()
            transcript = "\n".join(
                f"{'МП' if m['role'] == 'user' else 'Врач'}: {m['content']}" for m in st.session_state.messages
            )
            with st.spinner("ИИ-тренер оценивает диалог по СПИН..."):
                try:
                    res = client.chat.completions.create(
                        model=DEFAULT_MODEL,
                        messages=[{"role": "user", "content": build_coach_prompt(scenario, transcript)}],
                        temperature=0.2,
                        max_tokens=900,
                    )
                    ev = parse_json_safe(res.choices[0].message.content)
                    st.session_state.evaluation = ev
                    if save_session(
                        st.session_state.rep_name, scenario, DEFAULT_MODEL, st.session_state.messages, ev
                    ):
                        st.toast("Результат и переписка сохранены", icon="✅")
                except Exception as exc:
                    st.error(f"Не удалось получить разбор: {exc}")

    if st.session_state.get("evaluation"):
        ev = st.session_state.evaluation
        sc = ev.get("scores", {})
        st.markdown(
            f"""
            <div class="coach-box">
                <strong>Итог визита ({ev.get('overall_score', 0)}/10):</strong> {html.escape(str(ev.get('verdict', '')))}
            </div>
            <div class="score-grid">
                <div class="score-card"><div class="val">{sc.get('S', 0)}/10</div><div class="lbl">S · Ситуация</div></div>
                <div class="score-card"><div class="val">{sc.get('P', 0)}/10</div><div class="lbl">P · Проблема</div></div>
                <div class="score-card"><div class="val">{sc.get('I', 0)}/10</div><div class="lbl">I · Последствия</div></div>
                <div class="score-card"><div class="val">{sc.get('N', 0)}/10</div><div class="lbl">N · Выгода</div></div>
                <div class="score-card"><div class="val">{sc.get('clinical', 0)}/10</div><div class="lbl">Клиника</div></div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("#### ✅ Что получилось хорошо")
            for item in ev.get("strengths", []):
                st.markdown(f"- {item}")
        with col2:
            st.markdown("#### 🎯 Что упущено из СПИН")
            for item in ev.get("missed_points", []):
                st.markdown(f"- {item}")
        if ev.get("better_phrases"):
            st.markdown("#### 💬 Как можно было сказать сильнее")
            for phrase in ev["better_phrases"]:
                st.info(phrase)

    user_input = st.chat_input("Напишите реплику врачу...")
    if user_input:
        st.session_state.messages.append({"role": "user", "content": user_input})
        client = get_ai_client()
        api_messages = [
            {"role": "system", "content": build_doctor_prompt(scenario)}
        ] + st.session_state.messages
        with st.spinner("Врач отвечает..."):
            try:
                res = client.chat.completions.create(
                    model=DEFAULT_MODEL,
                    messages=api_messages,
                    temperature=0.6,
                    max_tokens=220,
                )
                reply = res.choices[0].message.content
            except Exception as exc:
                reply = f"Ошибка OpenRouter: {exc}"
        st.session_state.messages.append({"role": "assistant", "content": reply})
        st.rerun()
