---
layout: default
title: "לוסי ברונז | כתבות צבע · ברזיל 2027 · WSL Data Hub"
description: "לוסיה רוברטה טאף ברונז — כתבת צבע על הפנים של הענף, האופי הבלתי-שביר וארון התארים המלא של לוסי ברונז לקראת מונדיאל ברזיל 2027."
permalink: /world-cup/lucy-bronze/
lang: he
---

<style>
  /* Literal Museum Trophy Cabinet Styling */
  .trophy-cabinet {
    background: linear-gradient(180deg, #101419 0%, #0b0e12 50%, #090b0f 100%);
    box-shadow:
      inset 0 1px 0 rgba(251, 191, 36, 0.22),
      inset 0 0 60px rgba(0, 0, 0, 0.85),
      0 20px 50px rgba(0, 0, 0, 0.45);
  }
  .cabinet-glass-sheen {
    background: linear-gradient(118deg, rgba(255,255,255,0.055) 0%, rgba(255,255,255,0.015) 28%, transparent 45%, rgba(251,191,36,0.03) 78%, rgba(255,255,255,0.04) 100%);
  }
  .cabinet-shelf {
    position: relative;
    background: radial-gradient(ellipse 70% 55% at 50% 0%, rgba(251, 191, 36, 0.13) 0%, rgba(16, 185, 129, 0.04) 45%, transparent 78%);
  }
  .cabinet-ledge {
    height: 12px;
    background: linear-gradient(180deg, #3c2a1b 0%, #261910 52%, #140d08 100%);
    border-top: 1px solid rgba(251, 191, 36, 0.38);
    border-bottom: 1px solid rgba(0, 0, 0, 0.9);
    box-shadow: 0 8px 18px rgba(0, 0, 0, 0.72);
  }
  .trophy-item {
    position: relative;
    transition: transform 0.25s cubic-bezier(0.22, 1, 0.36, 1), filter 0.25s ease;
  }
  .trophy-item svg {
    position: relative;
    overflow: visible;
    animation: trophyFloat 5.5s ease-in-out infinite;
    filter: drop-shadow(0 5px 8px rgba(0, 0, 0, 0.65));
    transition: filter 0.25s ease, transform 0.25s ease;
  }
  .trophy-item:nth-child(even) svg {
    animation-delay: -2.2s;
  }
  .trophy-item:nth-child(3n) svg {
    animation-delay: -3.8s;
  }
  @keyframes trophyFloat {
    0%, 100% { transform: translateY(0px); filter: drop-shadow(0 5px 8px rgba(0, 0, 0, 0.65)) brightness(1); }
    50% { transform: translateY(-2px); filter: drop-shadow(0 7px 12px rgba(251, 191, 36, 0.22)) brightness(1.1); }
  }
  .trophy-item::before {
    content: "";
    position: absolute;
    inset: -10px -6px 0 -6px;
    border-radius: 12px;
    background: radial-gradient(ellipse 65% 70% at 50% 25%, rgba(251, 191, 36, 0.28) 0%, transparent 75%);
    opacity: 0;
    transition: opacity 0.25s ease;
    pointer-events: none;
  }
  .trophy-item:hover,
  .trophy-item:focus-visible,
  .trophy-item.is-active {
    transform: translateY(-5px);
    outline: none;
  }
  .trophy-item:hover svg,
  .trophy-item:focus-visible svg,
  .trophy-item.is-active svg {
    filter: drop-shadow(0 8px 16px rgba(251, 191, 36, 0.42)) brightness(1.18);
  }
  .trophy-item:hover::before,
  .trophy-item:focus-visible::before,
  .trophy-item.is-active::before {
    opacity: 1;
  }
  .cabinet-sheen-sweep {
    position: absolute;
    inset: 0;
    background: linear-gradient(108deg, transparent 36%, rgba(255, 255, 255, 0.06) 46%, rgba(253, 224, 71, 0.07) 50%, transparent 60%);
    transform: translateX(-100%);
    animation: cabinetSweep 7s ease-in-out infinite;
    pointer-events: none;
  }
  @keyframes cabinetSweep {
    0%, 55% { transform: translateX(-110%); }
    100% { transform: translateX(115%); }
  }
  @media (prefers-reduced-motion: reduce) {
    .trophy-item svg, .cabinet-sheen-sweep { animation: none; }
  }
  .trophy-base-shadow {
    width: 34px;
    height: 5px;
    border-radius: 9999px;
    background: radial-gradient(ellipse at center, rgba(0,0,0,0.85) 0%, transparent 75%);
    margin: 2px auto 0;
  }
  .brass-plaque {
    background: linear-gradient(135deg, #2a2114 0%, #1c160d 50%, #271e12 100%);
    border: 1px solid rgba(217, 174, 84, 0.48);
    box-shadow: inset 0 1px 0 rgba(253, 230, 138, 0.2), 0 4px 14px rgba(0,0,0,0.45);
  }
  .career-panel {
    background: linear-gradient(180deg, #0c1218 0%, #090d12 100%);
    box-shadow: inset 0 1px 0 rgba(16, 185, 129, 0.2), 0 16px 40px rgba(0, 0, 0, 0.35);
  }
  .career-rail {
    position: relative;
  }
  .career-rail::before {
    content: "";
    position: absolute;
    top: 8px;
    bottom: 8px;
    right: 11px;
    width: 2px;
    background: linear-gradient(180deg, rgba(251, 191, 36, 0.7) 0%, rgba(16, 185, 129, 0.55) 55%, rgba(251, 191, 36, 0.3) 100%);
  }
  .career-node-dot {
    position: relative;
    z-index: 2;
    box-shadow: 0 0 0 4px #0b1016, 0 0 12px rgba(251, 191, 36, 0.45);
  }
</style>

<article class="max-w-4xl mx-auto" dir="rtl">

  <!-- Back & Eyebrow -->
  <div class="flex flex-wrap items-center justify-between gap-2 mb-5">
    <a href="{{ '/world-cup/' | relative_url }}" class="inline-flex items-center gap-1.5 text-xs font-mono text-neutral-500 hover:text-neutral-900 dark:text-neutral-400 dark:hover:text-white transition-colors">
      <span>→ חזרה לאזור ברזיל 2027</span>
    </a>
    <span class="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-[11px] font-mono font-semibold bg-amber-400/15 text-amber-700 dark:text-amber-300 border border-amber-400/35">
      <span>🇧🇷</span>
      <span>כתבות צבע · ברזיל 2027 · #01</span>
    </span>
  </div>

  <!-- Hero Header -->
  <header class="relative overflow-hidden rounded-2xl border border-emerald-500/30 bg-gradient-to-br from-[#071a14] via-[#0b1320] to-[#121215] text-white p-6 sm:p-8 mb-9 shadow-lg">
    <div class="absolute -top-24 -left-24 w-64 h-64 rounded-full bg-emerald-500/15 blur-3xl pointer-events-none"></div>
    <div class="absolute -bottom-24 -right-24 w-64 h-64 rounded-full bg-amber-400/15 blur-3xl pointer-events-none"></div>

    <div class="relative z-10 flex flex-col sm:flex-row items-center sm:items-start gap-6">
      <div class="w-28 h-28 sm:w-36 sm:h-36 shrink-0 rounded-2xl overflow-hidden border-2 border-amber-400/60 shadow-lg bg-black/40">
        <img src="{{ '/assets/images/world_cup/lucy_bronze.jpg' | relative_url }}"
             alt="לוסי ברונז"
             class="w-full h-full object-cover object-top">
      </div>
      <div class="space-y-3 text-center sm:text-start">
        <div class="text-[11px] font-mono uppercase tracking-wider text-amber-300 font-bold">
          ENGLAND · GROUP B · FEATURE STORY #01
        </div>
        <h1 class="text-2xl sm:text-3xl md:text-4xl font-bold tracking-tight text-white leading-snug">
          לוסיה רוברטה טאף ברונז
        </h1>
        <p class="text-xs sm:text-sm text-neutral-300 leading-relaxed max-w-2xl">
          הפנים של הענף, המפלצת המנטלית שלא יודעת לוותר, וארון התארים שמסרב להיסגר.
        </p>
        <div class="flex flex-wrap items-center justify-center sm:justify-start gap-2 pt-1 text-[11px] font-mono">
          <span class="px-2.5 py-1 rounded-md bg-white/5 border border-white/10 text-neutral-200">🏴󠁧󠁢󠁥󠁮󠁧󠁿 150 הופעות בנבחרת</span>
          <span class="px-2.5 py-1 rounded-md bg-amber-400/15 border border-amber-400/30 text-amber-200">5× ליגת האלופות</span>
          <span class="px-2.5 py-1 rounded-md bg-emerald-500/15 border border-emerald-400/30 text-emerald-200">2× אלופת אירופה</span>
          <span class="px-2.5 py-1 rounded-md bg-white/5 border border-white/10 text-neutral-200">9× FIFPRO World 11</span>
        </div>
      </div>
    </div>
  </header>

  <!-- Article Body (Exact User Text) -->
  <section class="max-w-3xl mx-auto space-y-4 text-[15px] sm:text-base leading-relaxed text-neutral-800 dark:text-neutral-200 mb-12">
    <p>האם צריך להציג את לוסי ברונז? האם צריך להציג כל אחת משאר השחקניות שאכתוב עליהן? כנראה שלא.</p>

    <p>ובכל זאת, אם אתם רוצים להכיר את הפנים של הענף, כדאי להכיר את הנשים שמאחורי אותם הפנים.</p>

    <p>כרגיל, איני מתיימר להיות מאוד אובייקטיבי, ובמקרה הזה גם לא ממש מקצועי, כי המטרה פה היא לספר את הסיפור כולו.</p>

    <p>זאת לא הפעם הראשונה שאני כותב עליה, כתבתי עליה אחרי הזכייה ביורו בשוויץ. שם סקרתי את קורות חייה, את האופי שלה, והבנתי שהיא תהיה לנצח דמות וקול בראש שלי כשאחשוב על החיים ועל המשחק, על כן אשתמש בעיקר במה שכתבתי אז.</p>

    <p>"הבחירה דווקא בלוסי ברונז חוטאת לשאר השחקניות בנבחרת הזאת. כי האופי של לאה וויליאמסון, הטורניר המצוין של לורן ג'יימס, ה-AURA של קלואי קלי, הרעש והבלגן סביב ג'ס קארטר, ההתפתחות המוזרה של האנה המפטון, החלוצה שהפכה לשוערת במקרה, או סתם שלישיית הקישור של וואלש (שלא תחמיא לך גם אם החיים שלה תלויים בזה), סטנוויי (האיזון המושלם לשני ההפכים שבאים לפניה ואחריה) וטוני (שאיבדה הורה ב-2023 ומיררה בבכי אחרי שריקת הסיום) שהיו "רק" טובות, שוות גם הן, כל אחת בנפרד, טור משל עצמן.</p>

    <p>אפשר גם לדבר על מישל אג'יימאן שלא הייתה אמורה להיות בכלל פקטור ובכל זאת הייתה סופר משמעותית. זו הייתה א.ב.ג (אגי ביבר-ג'ונס) שהייתה אמורה להיות המחליפה של רוסו, אבל מישל הייתה שם בשביל להחזיר את אנגליה לחיים מול שבדיה ומול איטליה (ולמודאגים, א.ב.ג כבשה שער בהזדמנות שניתנה לה, עוד שחקנית טובה שלא בטוטנהאם).</p>

    <p>זה בקלות יכול היה להיות גם הסיפור של סארינה, מאמנת שהגיעה ל-5 גמרים ב-5 הטורנירים האחרונים והפסידה רק לארה"ב (עם הולנד) וספרד (עם אנגליה) המפלצתיות, אבל זה הסיפור של לוסי ברונז.</p>

    <p>אז מי היא לוסי ברונז? לוסיה רוברטה טאף ברונז נולדה באנגליה (בברוויק-אפון-טוויד שבצפון-מזרח המדינה), לאבא פורטוגזי ואמא אנגליה. היא התחילה את הקריירה, כמו כל שכבת הגיל הזאת, בקבוצת בנים מקומית עם חברותיה (לוסי סטאניפורת' ועוד) עד גיל 12. מאז, בשל חוקי ה-FA, היא הייתה צריכה לתור אחר קבוצת בנות. היא מצאה אחת כזאת במרחק של שעה נסיעה מהבית ואבא ואמא ברונז היו לוקחים אותה לאימונים.</p>

    <p>היא התחילה בסנדרלנד בגיל 16 והגיעה יחד עם עוד שחקניות נבחרת אנגליה בעתיד לגמר ה-FA Cup מול ארסנל המפלצתית וההיסטורית (ואפילו נבחרה לשחקנית המשחק).</p>

    <p>ואז הגיעה ההצעה לשחק באמריקה (בקולג' בצפון קרוליינה שהיא כמובן זכתה בו באליפות), המקום בו היא התפתחה והפכה להיות שחקנית מן המניין והבינה שזה אשכרה יכול להיות המקצוע שלה.</p>

    <p>לאחר שחזרה מארה"ב כי קברניטי הנבחרת הסבירו לה שזאת הדרך היחידה שלה לקבל זימון, היא חזרה לשחק בסנדרלנד, משם לאברטון, משם קפצה לליברפול וזכתה בשתי אליפויות, משם לסיטי, זכתה גם שם באליפות (וגביע). ואז היא הפכה להיות טובה. כאילו ממש טובה. וכשהליגה הפכה קטנה עליה (וטורניר גביע עולם מדהים ב-2015 בקנדה) היא קפצה לקבוצה הכי גדולה בהיסטוריה של הספורט, ליון. (אולי לחברי ה"דרים טים" של 92 יהיה מה להגיד ולהתווכח).</p>

    <p>"האסטרטגיה של ליון", אמרה ברונז כאשר היא נשאלה על ההבדלים בין הליגה האנגלית, הספרדית והצרפתית, "הייתה להביא את השחקניות הכי טובות לעמדה שלהן ולראות איך הן יסתדרו יחד".</p>

    <p>ובכן, 3 עונות, בכל עונה אליפות מקומית, גביע מקומי וליגת האלופות. נראה לי הסתדר להן שם.</p>

    <p>משם (אחרי עוד קדנציה בסיטי) היא עברה לברצלונה והשלימה אותה לקבוצה הטובה בעולם.</p>

    <p>עם אייטנה בונמאטי ×2 בלון ד'אור ואלכסיה פוטייאס ×2 בלון ד'אור (מאז יש לשניהם עוד אחד).</p>

    <p>היא למדה ספרדית, קצת קטלאנית, ויחד עם קירה וואלש ואונה באטייה (מי שהחליפה אותה לאחר שעזבה) ועוד מפלצות כדורגל, נוצרה לה עוד קבוצה מושלמת עם לוסי ברונז.</p>

    <p>ומשם ועד היום היא בצ'לסי, עוד קבוצה כשרונית שזכתה בכל תואר אפשרי חוץ מצ'מפיונס שהן הפסידו בחצי לברצלונה (שבעצמה הפסידה בגמר לארסנל של כל השמות שהיו בתחילת הטקסט).</p>

    <p>זכיות בכל מקום באינסוף תארים, שני גביעי אירופה עם נבחרת אנגליה, והיא חגגה 150 הופעות בנבחרת לאחרונה.</p>

    <p>וכל זה לא משנה מספיק.</p>

    <p>כי היא מפלצת מנטלית. מפלצת!</p>

    <p>הקריירה שלה התפתחה יחד וקצת במקביל לענף וזה קצת חמוד לשים את שני הגרפים האלה צמודים זה לזה בשביל להבין איך היא הפכה מעוד פוטנציאל אדיר (קצת כמו הענף) לסלבריטאית וכוכבת בפרסומות שמסוגלת להתפרנס יפה מהיותה שחקנית (קצת כמו הכסף שנכנס לענף).</p>

    <p>מקצועית, היא שילוב של קייל ווקר, ואן דייק ותומאס מולר רק בהגנה.</p>

    <p>היא מאוד חזקה וגם די מהירה והיא קוראת ומבינה את המשחק בצורה מצוינת, מה שחוסך ממנה את הצורך בספרינט או אם תרצו (ראיתי מלא פעמים שהיא עושה את זה) דווקא גורם לה לתת ספרינט ולהקדים את שחקנית ההתקפה/קישור בחצי של היריבה ולחטוף את הכדור.</p>

    <p>מתחילת העונה הנוכחית היא גם עברה לשחק כבלמית, ותעשו את עצמכן מופתעים, היא מעולה גם שם. אם כי בריאיון בסוף השבוע הנוכחי שעשתה לBBC היא סיפרה שהיא אוהבת יותר לשחק על הקו ולרוץ, אבל המטרה היא לשחק כמה שיותר וזה הצעד הנכון לקריירה שלה.</p>

    <p>(נשמתם? שרדתם את החלק המקצועי? נחזור לסיפור 😜).</p>

    <p>היא שם לגיטימי בדיון על שחקנית ההגנה הטובה בכל הזמנים, אף אם היא עצמה לא מכריזה על עצמה כגדולת השחקניות בהגנה, היא בהחלט מכירה בעצמה כשחקנית אגדית (איזה כיף זה אוטיזם, אין צורך לשקר ולהגיד "לא יש גם עוד שחקניות טובות", לא, היא חושבת שהיא לא הכי טובה ,היא ציינה את ווינדי רונארד ויהיה קצת קשה להתכווח על הקביעה הזו, אבל היא מאוד מאמינה שהיא טובה מאוד והיא טופ עולמי והיא אומרת את זה בכל פעם שהיא נשאלת על האיכויות שלה כשחקנית).</p>

    <p>וואו כמה כתבתי בלי להזכיר את המילה אוטיזם (הערת העורך: ובכן, הזכרת את זה בסוף הפסקה הקודמת). למרות שזאת הייתה הסיבה לבחור בה על פני כל סיפור אחר בנבחרת הזאת.</p>

    <p>אז כן, לוסי היא משלנו (וגם משלכם אם יש לכם ADHD).</p>

    <p>היא דוברת ספרדית, צרפתית, אנגלית וקצת פורטוגזית, היא אוהבת מתמטיקה מאוד (הריאיון שלה אחרי המשחק מול שבדיה שבו היא הסבירה ממש יפה את ההסתברויות בדו-קרב פנדלים), היא מציירת לא רע, היא לכאורה (היא עצמה מפקפקת בכך שניתן להגדיר את זה "מנגנת") מנגנת על סקסופון, היא שונאת רעש ובלגן, היא שונאת שמחבקים אותה (פחות חיבוקים חברים, קוביד טיים היה כיף) ולא שמה זין על אלה שחווים אותה כמוזרה.</p>

    <p>והאופי, אלוהים איזה אופי.</p>

    <p>לשחק עם שוק שבורה כל הטורניר ולקחת פנדל מכריע במשחק הבלהות מול שוודיה, ניחא.<br>
    לשחק במדי ברצלונה עם קרע במיניסקוס, ניחא.<br>
    לזכות בכל מועדון שהיא הגיעה אליו ביותר מתואר אחד, ניחא.<br>
    להיות מנטורית של לורן ג'יימס, ניחא (זה כבר אולי לטקסט על LJ).<br>
    ללמוד לדבר בראיונות למרות שהיא שנאה את זה, ניחא.<br>
    להסתכל למצלמה בעיניים (או בעינית אם תרצו) למרות שהיא לא סובלת קשר עין, ניחא.<br>
    להיות קפטנית ולהידרש להיות קולנית, ניחא.<br>
    להיות אדם שנלחם בכל קושי שלו, באובססיביות אוטיסטית רק בשביל להשתפר כאדם וכשחקנית, ניחא.<br>
    הבנתם.</p>

    <p>היא לא מוותרת.<br>
    היא לא מסוגלת לוותר.<br>
    המוח שלה לא יודע לוותר.<br>
    לוותר מבחינתה זה כמו סמול טוק, משהו חברתי מפגר שמישהו המציא בשביל שאחרים ירגישו בנוח.</p>

    <p>באחד הראיונות שראיתי כשהמראיינת שואלת "מה תרצי שהאסוציאציה של אנשים תהיה ברגע שהם שומעים את השם לוסי ברונז?" היא ענתה "אל תוותרו אף פעם".</p>

    <p>היא תגיד שיש דברים שאנשים לא אמורים להיות רשאים לכתוב ברשתות החברתיות אחרי סערת ג'ס קארטר, כי היא מאמינה בזה מבלי לפחד מ"הרעש" שזה יעשה סביב הנבחרת תוך כדי הטורניר.</p>

    <p>וכשהיא אומרת "אעשה הכול בשביל החולצה הזאת", היא מתכוונת לזה מילולית.<br>
    בגמר היא נקעה את הרגל. השנייה, לא זאת השבורה, ורק אז היא הוחלפה.</p>

    <p>היא התמודדה עם ACL בגיל 20 בלי צוות פיזיו תומך, היא עשתה את זה די לבדה. ילדה בת 20 שסוף סוף קיבלה הכרה באנגליה למדה הכול על ACL והכינה לעצמה, לבד, תוכנית שיקום ואימונים כי הענף בזמנו לא ממש העסיק יותר מדי אנשי מקצוע ב"מסביב" (לא שהעסיק יותר מדי אנשי מקצוע בכדורגל עצמו, אם נהיה כנים).</p>

    <p>היא התמודדה עם פציעות ברך מוזרות בברצלונה ויצאה מהן מפלצת פיזית אחרי שלמדה את כל מה שיש לאינטרנט להציע על פציעות ברך.</p>

    <p>היא פשוט לא מסוגלת לוותר.<br>
    והיא שחקנית צ'לסי (שזו בעיה קטנה) שזכו איך לא, ב-3 תארים (לא בליגת האלופות).</p>

    <p>לוסי ברונז היא דמות למופת.<br>
    למרות שהיא גדלה בתנאים מעולים יחסית ולמרות שהסיפור שלה על תחילת הקריירה ועל הימים בהם היא גם הייתה ממלצרת וגם הייתה משחקת לא ממש נדירים בדור הזה של השחקניות, היא דמות לחיקוי לא רק כי הצליחה, אלא כי הצליחה בדרכה שלה.</p>

    <p>היא אמרה לכולן שהיא לפעמים מעדיפה להיות לבדה ושקטה והיא יודעת להגיד לא למדיה כשלא נוח לה, אבל בלי לוותר לעצמה או לתרץ לעצמה תירוצים.</p>

    <p>היא יודעת מה זה יותר מדי ומתי היא סתם רוכבת על זה.<br>
    לוסי ברונז לא מוותרת כי היא פיזית או ביולוגית לא מסוגלת לעשות זאת.<br>
    תחשבו כמה קשה זה לעבור ל-3 מדינות שונות, בטח כשאת על הרצף.<br>
    ללמוד 3 שפות שונות, להתרגל לכדורגל של ברצלונה שהוא שונה מכל מקום אחר, להגיע לנבחרת אנגליה של אלכס סקוט, פארה ווליאימס, רייצ'ל יאנקי, קאז קרני, ולהתברג שם.</p>

    <p>ולמי שיש ספק שהיא תחזור מהפציעה הזאת בכושר טוב ומשתמש בגילה על מנת להגיד את זה, ראשית שיראה את מרתה מברזיל בגילה, שנית שיקרא שוב כי הוא לא הבין במי מדובר.</p>

    <p>היא חזרה לעונה קשה של צ'לסי, והעונה שלאחריה(הנוכחית) היא מנהיגה את הספינה שכולם חשבו לכזאת שלא תזכה באליפות כמה שנים, לשיוט באגם הליגה האנגלית.</p>

    <p>לסבול את אלה טון ואת גרייס קלינטון (מחבקת עצים ידועה) בחדרי ההלבשה (דמיינו את שחר חסון ואודי כגן שמשום מה ממש טובים בכדורגל) כשכל מה שאת רוצה זה שקט ושיחות רנדומליות עם לורן ג'יימס.</p>

    <p>היא מספרת על כך שרוטינת שעות לפני המשחק שלה לא קיימת. יש שחקניות שיש להן אמונות טפלות או סדר מדויק לאיזה טייפ מדביקים איפה, והיא לא משקיעה מאמץ בליצור לה אחת כזאת, כי זה דורש ממנה יותר מדי אנרגיה. ולכן היא תהיה עם עצמה רגועה עד החימום, אבל במשחק היא תהיה מרוכזת ב-100% ואת זה היא לא חשה צורך לשנות.</p>

    <p>אולי הדבר הכי יפה, וזה לסיום, היא אמרה בראיון ב-BBC שבו היא דיברה לראשונה על האבחנות שלה: "רוב החברות שלי פשוט הגיבו ב-'ברור לי' ברגע שאמרתי להן שאובחנתי, והן אמרו זאת פשוט את".</p>

    <p>המשמעות של להיות את זה להיות קפטנית אחרי שהיה מאמן שלא נתן לה את הסרט כי היא לא קולנית מספיק, ולהגיע למעמד הזה מבלי לוותר על להיות את ומבלי לפחד לשפר בדיוק את אותו ה"את".</p>

    <p>עוד מעט אולי תבוא שורת ערך הוויקיפדיה שלה, אבל היא הרבה יותר משחקנית כדורגל — היא דמות להשראה.<br>
    תהיו לוסי ברונז.</p>

    <p>ואלוהיי, אם כבר מדברים וזה, תביא אותה לספרס לעונת פרישה. זאת הדרך היחידה שלנו (בקבוצת הנשים) להניף גביע, סבבה."</p>
  </section>

  <!-- LITERAL 3-TIER MUSEUM TROPHY CABINET -->
  <section id="lucy-trophy-cabinet" class="mb-12" aria-label="ארון התארים של לוסי ברונז">
    <!-- Accessible Zero-Size SVG Symbol Definitions (NOT display:none so gradients render!) -->
    <svg width="0" height="0" style="position:absolute;width:0;height:0;overflow:hidden" aria-hidden="true" focusable="false">
      <defs>
        <linearGradient id="goldGrad" x1="0%" y1="0%" x2="100%" y2="100%">
          <stop offset="0%" stop-color="#fef9c3"/>
          <stop offset="35%" stop-color="#fbbf24"/>
          <stop offset="70%" stop-color="#d97706"/>
          <stop offset="100%" stop-color="#78350f"/>
        </linearGradient>
        <linearGradient id="silverGrad" x1="0%" y1="0%" x2="100%" y2="100%">
          <stop offset="0%" stop-color="#ffffff"/>
          <stop offset="35%" stop-color="#e2e8f0"/>
          <stop offset="72%" stop-color="#94a3b8"/>
          <stop offset="100%" stop-color="#475569"/>
        </linearGradient>
        <linearGradient id="platinumGrad" x1="0%" y1="0%" x2="0%" y2="100%">
          <stop offset="0%" stop-color="#f8fafc"/>
          <stop offset="50%" stop-color="#cbd5e1"/>
          <stop offset="100%" stop-color="#64748b"/>
        </linearGradient>
        <linearGradient id="roseGrad" x1="0%" y1="0%" x2="100%" y2="100%">
          <stop offset="0%" stop-color="#fda4af"/>
          <stop offset="55%" stop-color="#e11d48"/>
          <stop offset="100%" stop-color="#881337"/>
        </linearGradient>

        <!-- 1. UWCL Trophy: Iconic Women's Champions League spiraling silver amphora with curved ribbon arms -->
        <symbol id="ico-uwcl" viewBox="0 0 64 78">
          <!-- Sweeping twisting ribbon handles -->
          <path d="M22 14 C10 11 7 25 14 36 C18 42 24 44 27 46" fill="none" stroke="url(#silverGrad)" stroke-width="3.6" stroke-linecap="round"/>
          <path d="M42 14 C54 11 57 25 50 36 C46 42 40 44 37 46" fill="none" stroke="url(#silverGrad)" stroke-width="3.6" stroke-linecap="round"/>
          <!-- Central slender spiraling chalice -->
          <path d="M23 9 C28 7 36 7 41 9 L38 40 C37 47 35 51 32 53 C29 51 27 47 26 40 Z" fill="url(#silverGrad)"/>
          <!-- Subtle spiral highlight -->
          <path d="M26 16 Q32 22 38 19 M26 28 Q32 34 37 31" fill="none" stroke="#ffffff" stroke-opacity="0.65" stroke-width="1.3"/>
          <!-- Pedestal stem & dark octagonal base -->
          <rect x="28.5" y="51" width="7" height="10" rx="1.5" fill="url(#silverGrad)"/>
          <path d="M19 61 L45 61 L48 70 L16 70 Z" fill="#1e293b" stroke="#94a3b8" stroke-width="1"/>
          <rect x="23" y="64" width="18" height="3" rx="1" fill="url(#goldGrad)"/>
        </symbol>

        <!-- 2. UEFA Women's Euro Trophy: Tall sculptural narrow cup with flared curved arms -->
        <symbol id="ico-euro" viewBox="0 0 64 78">
          <path d="M24 12 C15 16 14 33 25 42" fill="none" stroke="url(#silverGrad)" stroke-width="3.2" stroke-linecap="round"/>
          <path d="M40 12 C49 16 50 33 39 42" fill="none" stroke="url(#silverGrad)" stroke-width="3.2" stroke-linecap="round"/>
          <!-- Slender flared body -->
          <path d="M25 8 L39 8 L36 44 C35.5 48 34 51 32 52 C30 51 28.5 48 28 44 Z" fill="url(#goldGrad)"/>
          <ellipse cx="32" cy="8.5" rx="7" ry="2.2" fill="#fef9c3"/>
          <rect x="29.5" y="51" width="5" height="10" fill="url(#goldGrad)"/>
          <path d="M20 61 L44 61 L46 70 L18 70 Z" fill="#0f172a" stroke="#fbbf24" stroke-width="1.1"/>
          <rect x="24" y="64.5" width="16" height="2.6" rx="1" fill="url(#silverGrad)"/>
        </symbol>

        <!-- 3. Finalissima: Flowing twin-ribbon sculptural trophy -->
        <symbol id="ico-finalissima" viewBox="0 0 64 78">
          <path d="M24 12 C18 22 36 30 28 48" fill="none" stroke="url(#silverGrad)" stroke-width="4.2" stroke-linecap="round"/>
          <path d="M40 12 C46 22 28 30 36 48" fill="none" stroke="url(#goldGrad)" stroke-width="4.2" stroke-linecap="round"/>
          <circle cx="32" cy="14" r="5" fill="url(#goldGrad)"/>
          <rect x="27" y="48" width="10" height="12" rx="2" fill="url(#silverGrad)"/>
          <path d="M19 60 L45 60 L47 70 L17 70 Z" fill="#1e293b" stroke="#fbbf24" stroke-width="1"/>
        </symbol>

        <!-- 4. WSL League Trophy: Iconic tall silver & gold cup with winged handles -->
        <symbol id="ico-wsl" viewBox="0 0 64 78">
          <path d="M19 16 C9 15 9 30 19 36" fill="none" stroke="url(#silverGrad)" stroke-width="3.2" stroke-linecap="round"/>
          <path d="M45 16 C55 15 55 30 45 36" fill="none" stroke="url(#silverGrad)" stroke-width="3.2" stroke-linecap="round"/>
          <path d="M19 13 L45 13 L42 36 C41 44 37 49 32 51 C27 49 23 44 22 36 Z" fill="url(#silverGrad)"/>
          <path d="M22 24 L42 24 L41 29 L23 29 Z" fill="url(#goldGrad)"/>
          <rect x="29" y="50" width="6" height="10" fill="url(#silverGrad)"/>
          <rect x="19" y="60" width="26" height="10" rx="2" fill="#1c1917" stroke="#fbbf24" stroke-width="1.1"/>
          <rect x="24" y="63.5" width="16" height="3" rx="1" fill="url(#goldGrad)"/>
        </symbol>

        <!-- 5. European League Trophy (D1 / Liga F / NCAA): Sculpted gold chalice -->
        <symbol id="ico-league" viewBox="0 0 64 78">
          <path d="M18 17 C10 18 11 32 21 36" fill="none" stroke="url(#goldGrad)" stroke-width="3" stroke-linecap="round"/>
          <path d="M46 17 C54 18 53 32 43 36" fill="none" stroke="url(#goldGrad)" stroke-width="3" stroke-linecap="round"/>
          <path d="M19 13 L45 13 L42 37 C41 44 36.5 49 32 51 C27.5 49 23 44 22 37 Z" fill="url(#goldGrad)"/>
          <path d="M24 13 L28 8 L32 12 L36 8 L40 13 Z" fill="#fef08a"/>
          <rect x="29" y="50" width="6" height="10" fill="url(#goldGrad)"/>
          <rect x="19" y="60" width="26" height="10" rx="2" fill="#292524" stroke="#f59e0b" stroke-width="1.1"/>
        </symbol>

        <!-- 6. FA Cup / Domestic Cup: Classic ornate silver trophy with domed lid & finial -->
        <symbol id="ico-cup" viewBox="0 0 64 78">
          <!-- Domed lid & finial -->
          <circle cx="32" cy="8" r="2.6" fill="url(#silverGrad)"/>
          <path d="M21 16 C23 10 41 10 43 16 Z" fill="url(#silverGrad)"/>
          <!-- Ornate scrolled handles -->
          <path d="M20 20 C11 19 10 34 21 38" fill="none" stroke="url(#silverGrad)" stroke-width="2.8" stroke-linecap="round"/>
          <path d="M44 20 C53 19 54 34 43 38" fill="none" stroke="url(#silverGrad)" stroke-width="2.8" stroke-linecap="round"/>
          <!-- Cup body -->
          <path d="M20 17 L44 17 L41 39 C40 45 36 49 32 51 C28 49 24 45 23 39 Z" fill="url(#silverGrad)"/>
          <rect x="29" y="50" width="6" height="10" fill="url(#silverGrad)"/>
          <rect x="19" y="60" width="26" height="10" rx="2" fill="#1e293b" stroke="#cbd5e1" stroke-width="1"/>
          <rect x="24" y="63.5" width="16" height="2.8" rx="1" fill="url(#silverGrad)"/>
        </symbol>

        <!-- 7. The Best FIFA Sculpted Trophy: Iconic platinum spire with football on top -->
        <symbol id="ico-fifa" viewBox="0 0 64 78">
          <!-- Iconic football sphere -->
          <circle cx="32" cy="17" r="10" fill="url(#silverGrad)" stroke="#ffffff" stroke-width="0.8"/>
          <path d="M25 12 Q32 16 39 12 M24 20 Q32 24 40 20 M32 7 L32 27" fill="none" stroke="#64748b" stroke-width="1.1" stroke-opacity="0.7"/>
          <!-- Sleek tapered spire -->
          <path d="M28 27 L36 27 L39.5 59 L24.5 59 Z" fill="url(#platinumGrad)"/>
          <path d="M27.5 31 L36.5 31" stroke="#334155" stroke-width="1.5"/>
          <rect x="19" y="59" width="26" height="11" rx="2" fill="#0f172a" stroke="#fbbf24" stroke-width="1.2"/>
          <rect x="24" y="63" width="16" height="3" rx="1" fill="url(#goldGrad)"/>
        </symbol>

        <!-- 8. UEFA Player of the Year: Iconic sculpted jersey/torso silhouette -->
        <symbol id="ico-uefa-poty" viewBox="0 0 64 78">
          <path d="M22 14 L27 11 L32 14 L37 11 L42 14 L48 22 L43 27 L40 24 L40 54 L24 54 L24 24 L21 27 L16 22 Z" fill="url(#silverGrad)"/>
          <path d="M28 24 L36 24 M28 31 L36 31 M28 38 L36 38" stroke="#64748b" stroke-width="1.4" stroke-linecap="round"/>
          <rect x="20" y="56" width="24" height="13" rx="2" fill="#0f172a" stroke="#94a3b8" stroke-width="1.1"/>
          <rect x="25" y="61" width="14" height="3" rx="1" fill="url(#goldGrad)"/>
        </symbol>

        <!-- 9. World Cup Medal & Silver Ball -->
        <symbol id="ico-medal" viewBox="0 0 64 78">
          <path d="M21 8 L29 34 L35 34 L43 8 L36 8 L32 23 L28 8 Z" fill="url(#roseGrad)"/>
          <circle cx="32" cy="48" r="17" fill="url(#silverGrad)" stroke="#ffffff" stroke-width="1.5"/>
          <circle cx="32" cy="48" r="12.5" fill="none" stroke="#64748b" stroke-width="1"/>
          <polygon points="32,38 35,44.5 42,45 36.5,49.5 38.5,56.5 32,52.5 25.5,56.5 27.5,49.5 22,45 29,44.5" fill="url(#goldGrad)"/>
        </symbol>

        <!-- 10. Golden Star / FIFPRO / BBC / PFA Award -->
        <symbol id="ico-star" viewBox="0 0 64 78">
          <polygon points="32,10 38.5,25 55,26.5 42.5,37 46.5,53 32,44.5 17.5,53 21.5,37 9,26.5 25.5,25" fill="url(#goldGrad)" stroke="#fef9c3" stroke-width="0.8"/>
          <rect x="20" y="57" width="24" height="11" rx="2" fill="#1c1917" stroke="#fbbf24" stroke-width="1.2"/>
          <rect x="25" y="61" width="14" height="2.8" rx="1" fill="url(#goldGrad)"/>
        </symbol>

        <!-- 11. MBE Cross Medallion -->
        <symbol id="ico-mbe" viewBox="0 0 64 78">
          <path d="M24 8 L40 8 L38 28 L26 28 Z" fill="url(#roseGrad)"/>
          <path d="M29 8 L35 8 L34.5 28 L29.5 28 Z" fill="#f8fafc" fill-opacity="0.55"/>
          <!-- Cross patonce -->
          <path d="M29 31 L35 31 L34 44 L47 43 L47 49 L34 48 L35 61 L29 61 L30 48 L17 49 L17 43 L30 44 Z" fill="url(#silverGrad)" stroke="#ffffff" stroke-width="0.9"/>
          <circle cx="32" cy="46" r="5.5" fill="url(#goldGrad)" stroke="#78350f" stroke-width="1"/>
        </symbol>
      </defs>
    </svg>

    <!-- Outer Cabinet Frame -->
    <div class="trophy-cabinet relative rounded-2xl border-2 border-amber-500/35 overflow-hidden text-white">
      <!-- Glass Reflection + Animated Metallic Sweep -->
      <div class="cabinet-glass-sheen absolute inset-0 pointer-events-none z-20"></div>
      <div class="cabinet-sheen-sweep z-20"></div>

      <!-- Cabinet Crown / Header -->
      <div class="relative z-10 px-5 sm:px-7 py-4 border-b border-amber-400/20 bg-black/40 flex flex-wrap items-center justify-between gap-3">
        <div>
          <div class="text-[10px] font-mono uppercase tracking-[0.2em] text-amber-300/90 font-bold">
            THE TROPHY CABINET · ארון התארים
          </div>
          <h2 class="text-lg sm:text-xl font-bold text-white tracking-tight mt-0.5">
            ארון התארים של לוסי ברונז
          </h2>
        </div>
        <div class="text-[11px] font-mono text-neutral-400">
          לחצו או רחפו על כל גביע להארת לוחית הפליז
        </div>
      </div>

      <!-- ==================== SHELF 1: THE SUMMIT (EUROPE & INTERNATIONAL) ==================== -->
      <div class="cabinet-shelf relative z-10 pt-5 pb-3 px-4 sm:px-6">
        <div class="flex items-center justify-between mb-3">
          <span class="text-[10px] font-mono uppercase tracking-widest text-amber-300/80 font-bold">
            מדף עליון · הפסגה (אירופה והנבחרת)
          </span>
          <span class="text-[10px] font-mono text-neutral-500">5× UWCL · 2× EURO · FINALISSIMA</span>
        </div>

        <div class="grid grid-cols-4 sm:grid-cols-8 gap-2 sm:gap-3 items-end justify-items-center">
          <!-- 5 Individual Champions League Trophies! -->
          <button type="button" class="trophy-item group flex flex-col items-center w-full py-1"
                  data-trophy-title="ליגת האלופות לנשים · 2017/18"
                  data-trophy-sub="אולימפיק ליון · זכייה ראשונה מתוך 5"
                  data-trophy-note="עונת הבכורה בליון — טרבל מושלם והזכייה הראשונה שלה באלופות.">
            <svg viewBox="0 0 64 78" class="w-11 h-14 sm:w-12 sm:h-16"><use href="#ico-uwcl"/></svg>
            <div class="trophy-base-shadow"></div>
            <span class="mt-1.5 text-[10px] font-mono font-bold text-neutral-200">UWCL</span>
            <span class="text-[9px] font-mono text-amber-300/90">2018 · ליון</span>
          </button>

          <button type="button" class="trophy-item group flex flex-col items-center w-full py-1"
                  data-trophy-title="ליגת האלופות לנשים · 2018/19"
                  data-trophy-sub="אולימפיק ליון · זכייה שנייה ברציפות"
                  data-trophy-note="4:1 על ברצלונה בגמר בבודפשט — עונה שבסיומה נבחרה לשחקנית השנה באירופה.">
            <svg viewBox="0 0 64 78" class="w-11 h-14 sm:w-12 sm:h-16"><use href="#ico-uwcl"/></svg>
            <div class="trophy-base-shadow"></div>
            <span class="mt-1.5 text-[10px] font-mono font-bold text-neutral-200">UWCL</span>
            <span class="text-[9px] font-mono text-amber-300/90">2019 · ליון</span>
          </button>

          <button type="button" class="trophy-item group flex flex-col items-center w-full py-1"
                  data-trophy-title="ליגת האלופות לנשים · 2019/20"
                  data-trophy-sub="אולימפיק ליון · שלוש מתוך שלוש"
                  data-trophy-note="השלימה שלוש עונות רצופות בליון עם אליפות, גביע וליגת האלופות בכל אחת מהן.">
            <svg viewBox="0 0 64 78" class="w-11 h-14 sm:w-12 sm:h-16"><use href="#ico-uwcl"/></svg>
            <div class="trophy-base-shadow"></div>
            <span class="mt-1.5 text-[10px] font-mono font-bold text-neutral-200">UWCL</span>
            <span class="text-[9px] font-mono text-amber-300/90">2020 · ליון</span>
          </button>

          <button type="button" class="trophy-item group flex flex-col items-center w-full py-1"
                  data-trophy-title="ליגת האלופות לנשים · 2022/23"
                  data-trophy-sub="ברצלונה · מהפך 3:2 על וולפסבורג"
                  data-trophy-note="זכתה באלופות כבר בעונה הראשונה בברצלונה — תוך שהיא מתמודדת עם פציעת ברך.">
            <svg viewBox="0 0 64 78" class="w-11 h-14 sm:w-12 sm:h-16"><use href="#ico-uwcl"/></svg>
            <div class="trophy-base-shadow"></div>
            <span class="mt-1.5 text-[10px] font-mono font-bold text-neutral-200">UWCL</span>
            <span class="text-[9px] font-mono text-amber-300/90">2023 · בארסה</span>
          </button>

          <button type="button" class="trophy-item group flex flex-col items-center w-full py-1"
                  data-trophy-title="ליגת האלופות לנשים · 2023/24"
                  data-trophy-sub="ברצלונה · זכייה חמישית בקריירה"
                  data-trophy-note="ניצחון 2:0 בגמר בבילבאו על האקסית ליון — תואר חמישי בליגת האלופות.">
            <svg viewBox="0 0 64 78" class="w-11 h-14 sm:w-12 sm:h-16"><use href="#ico-uwcl"/></svg>
            <div class="trophy-base-shadow"></div>
            <span class="mt-1.5 text-[10px] font-mono font-bold text-neutral-200">UWCL</span>
            <span class="text-[9px] font-mono text-amber-300/90">2024 · בארסה</span>
          </button>

          <!-- 2 Euro Trophies -->
          <button type="button" class="trophy-item group flex flex-col items-center w-full py-1"
                  data-trophy-title="אליפות אירופה · UEFA Euro 2022"
                  data-trophy-sub="נבחרת אנגליה · וומבלי"
                  data-trophy-note="כבשה שער קריטי בחצי הגמר מול שבדיה והניפה תואר אירופי ראשון בוומבלי.">
            <svg viewBox="0 0 64 78" class="w-11 h-14 sm:w-12 sm:h-16"><use href="#ico-euro"/></svg>
            <div class="trophy-base-shadow"></div>
            <span class="mt-1.5 text-[10px] font-mono font-bold text-amber-200">EURO</span>
            <span class="text-[9px] font-mono text-emerald-300">2022 · אנגליה</span>
          </button>

          <button type="button" class="trophy-item group flex flex-col items-center w-full py-1"
                  data-trophy-title="אליפות אירופה · UEFA Euro 2025"
                  data-trophy-sub="נבחרת אנגליה · שוויץ (בק-טו-בק)"
                  data-trophy-note="שיחקה את כל הטורניר עם שוק שבורה, כבשה פנדל מכריע מול שבדיה והגנה על התואר.">
            <svg viewBox="0 0 64 78" class="w-11 h-14 sm:w-12 sm:h-16"><use href="#ico-euro"/></svg>
            <div class="trophy-base-shadow"></div>
            <span class="mt-1.5 text-[10px] font-mono font-bold text-amber-200">EURO</span>
            <span class="text-[9px] font-mono text-emerald-300">2025 · אנגליה</span>
          </button>

          <!-- Finalissima 2023 -->
          <button type="button" class="trophy-item group flex flex-col items-center w-full py-1"
                  data-trophy-title="פיינליסימה · UEFA-CONMEBOL 2023"
                  data-trophy-sub="נבחרת אנגליה · מול ברזיל בוומבלי"
                  data-trophy-note="ניצחון בפנדלים על אלופת דרום אמריקה ברזיל לעיני יותר מ-83 אלף צופים.">
            <svg viewBox="0 0 64 78" class="w-11 h-14 sm:w-12 sm:h-16"><use href="#ico-finalissima"/></svg>
            <div class="trophy-base-shadow"></div>
            <span class="mt-1.5 text-[10px] font-mono font-bold text-neutral-200">FINALISSIMA</span>
            <span class="text-[9px] font-mono text-emerald-300">2023 · אנגליה</span>
          </button>
        </div>
      </div>
      <div class="cabinet-ledge"></div>

      <!-- ==================== SHELF 2: DOMESTIC LEAGUES & CUPS ==================== -->
      <div class="cabinet-shelf relative z-10 pt-5 pb-3 px-4 sm:px-6">
        <div class="flex items-center justify-between mb-3">
          <span class="text-[10px] font-mono uppercase tracking-widest text-amber-300/80 font-bold">
            מדף אמצעי · אליפויות וגביעים מקומיים
          </span>
          <span class="text-[10px] font-mono text-neutral-500">אנגליה · צרפת · ספרד · ארה"ב</span>
        </div>

        <div class="grid grid-cols-4 sm:grid-cols-8 gap-2 sm:gap-3 items-end justify-items-center">
          <!-- WSL x4 -->
          <button type="button" class="trophy-item group flex flex-col items-center w-full py-1"
                  data-trophy-title="אליפות אנגליה (WSL) · ×4"
                  data-trophy-sub="ליברפול (2013, 2014) · סיטי (2016) · צ'לסי (2024/25)"
                  data-trophy-note="זכתה באליפות אנגליה עם שלושה מועדונים שונים — כולל עונה ללא הפסד ושער אליפות בצ'לסי.">
            <div class="relative">
              <svg viewBox="0 0 64 78" class="w-10 h-14 sm:w-11 sm:h-14"><use href="#ico-wsl"/></svg>
              <span class="absolute -top-1 -left-1.5 px-1.5 py-0.5 rounded-full text-[9px] font-mono font-bold bg-amber-400 text-neutral-950 shadow">×4</span>
            </div>
            <div class="trophy-base-shadow"></div>
            <span class="mt-1.5 text-[10px] font-mono font-bold text-neutral-200">WSL</span>
            <span class="text-[9px] font-mono text-neutral-400">3 מועדונים</span>
          </button>

          <!-- Division 1 x3 -->
          <button type="button" class="trophy-item group flex flex-col items-center w-full py-1"
                  data-trophy-title="אליפות צרפת (D1 Féminine) · ×3"
                  data-trophy-sub="אולימפיק ליון (2017/18, 2018/19, 2019/20)"
                  data-trophy-note="שליטה מוחלטת בליגה הצרפתית לאורך כל שלוש העונות שלה בליון.">
            <div class="relative">
              <svg viewBox="0 0 64 78" class="w-10 h-14 sm:w-11 sm:h-14"><use href="#ico-league"/></svg>
              <span class="absolute -top-1 -left-1.5 px-1.5 py-0.5 rounded-full text-[9px] font-mono font-bold bg-amber-400 text-neutral-950 shadow">×3</span>
            </div>
            <div class="trophy-base-shadow"></div>
            <span class="mt-1.5 text-[10px] font-mono font-bold text-neutral-200">D1 צרפת</span>
            <span class="text-[9px] font-mono text-neutral-400">ליון</span>
          </button>

          <!-- Liga F x2 -->
          <button type="button" class="trophy-item group flex flex-col items-center w-full py-1"
                  data-trophy-title="אליפות ספרד (Liga F) · ×2"
                  data-trophy-sub="ברצלונה (2022/23, 2023/24)"
                  data-trophy-note="שתי אליפויות ספרד בשתי עונות, כולל עונה מושלמת וקוואדרופל ב-2023/24.">
            <div class="relative">
              <svg viewBox="0 0 64 78" class="w-10 h-14 sm:w-11 sm:h-14"><use href="#ico-league"/></svg>
              <span class="absolute -top-1 -left-1.5 px-1.5 py-0.5 rounded-full text-[9px] font-mono font-bold bg-amber-400 text-neutral-950 shadow">×2</span>
            </div>
            <div class="trophy-base-shadow"></div>
            <span class="mt-1.5 text-[10px] font-mono font-bold text-neutral-200">Liga F</span>
            <span class="text-[9px] font-mono text-neutral-400">ברצלונה</span>
          </button>

          <!-- FA Cup x3 -->
          <button type="button" class="trophy-item group flex flex-col items-center w-full py-1"
                  data-trophy-title="הגביע האנגלי (Women's FA Cup) · ×3"
                  data-trophy-sub="מנצ'סטר סיטי (2017, 2020) · צ'לסי (2025)"
                  data-trophy-note="הפכה את כאב ההפסד בגמר 2009 עם סנדרלנד לשלוש הנפות בוומבלי.">
            <div class="relative">
              <svg viewBox="0 0 64 78" class="w-10 h-14 sm:w-11 sm:h-14"><use href="#ico-cup"/></svg>
              <span class="absolute -top-1 -left-1.5 px-1.5 py-0.5 rounded-full text-[9px] font-mono font-bold bg-neutral-200 text-neutral-950 shadow">×3</span>
            </div>
            <div class="trophy-base-shadow"></div>
            <span class="mt-1.5 text-[10px] font-mono font-bold text-neutral-200">FA Cup</span>
            <span class="text-[9px] font-mono text-neutral-400">סיטי · צ'לסי</span>
          </button>

          <!-- League Cup x4 -->
          <button type="button" class="trophy-item group flex flex-col items-center w-full py-1"
                  data-trophy-title="גביע הליגה האנגלי (League Cup) · ×4"
                  data-trophy-sub="סיטי (2016, 2021/22) · צ'לסי (2024/25, 2025/26)"
                  data-trophy-note="כבשה את שער הניצחון בגמר 2016 במדי סיטי והוסיפה זכיות רצופות בצ'לסי.">
            <div class="relative">
              <svg viewBox="0 0 64 78" class="w-10 h-14 sm:w-11 sm:h-14"><use href="#ico-cup"/></svg>
              <span class="absolute -top-1 -left-1.5 px-1.5 py-0.5 rounded-full text-[9px] font-mono font-bold bg-neutral-200 text-neutral-950 shadow">×4</span>
            </div>
            <div class="trophy-base-shadow"></div>
            <span class="mt-1.5 text-[10px] font-mono font-bold text-neutral-200">League Cup</span>
            <span class="text-[9px] font-mono text-neutral-400">סיטי · צ'לסי</span>
          </button>

          <!-- French Cups (Coupe de France x2 + Super Cup x1) -->
          <button type="button" class="trophy-item group flex flex-col items-center w-full py-1"
                  data-trophy-title="גביע צרפת וסופר קאפ · ×3"
                  data-trophy-sub="אולימפיק ליון · גביע (2019, 2020) + סופר קאפ (2019)"
                  data-trophy-note="כבשה את הפנדל המכריע מול פ.ס.ז' בגמר הגביע הצרפתי של 2020.">
            <div class="relative">
              <svg viewBox="0 0 64 78" class="w-10 h-14 sm:w-11 sm:h-14"><use href="#ico-cup"/></svg>
              <span class="absolute -top-1 -left-1.5 px-1.5 py-0.5 rounded-full text-[9px] font-mono font-bold bg-neutral-200 text-neutral-950 shadow">×3</span>
            </div>
            <div class="trophy-base-shadow"></div>
            <span class="mt-1.5 text-[10px] font-mono font-bold text-neutral-200">גביעי צרפת</span>
            <span class="text-[9px] font-mono text-neutral-400">ליון</span>
          </button>

          <!-- Spanish Cups (Copa de la Reina x1 + Supercopa x2) -->
          <button type="button" class="trophy-item group flex flex-col items-center w-full py-1"
                  data-trophy-title="גביע המלכה וסופר קאפ ספרד · ×3"
                  data-trophy-sub="ברצלונה · גביע (2024) + סופר קאפ (2023, 2024)"
                  data-trophy-note="השלימה זכייה בכל תואר מקומי אפשרי בספרד במדי ברצלונה.">
            <div class="relative">
              <svg viewBox="0 0 64 78" class="w-10 h-14 sm:w-11 sm:h-14"><use href="#ico-cup"/></svg>
              <span class="absolute -top-1 -left-1.5 px-1.5 py-0.5 rounded-full text-[9px] font-mono font-bold bg-neutral-200 text-neutral-950 shadow">×3</span>
            </div>
            <div class="trophy-base-shadow"></div>
            <span class="mt-1.5 text-[10px] font-mono font-bold text-neutral-200">גביעי ספרד</span>
            <span class="text-[9px] font-mono text-neutral-400">ברצלונה</span>
          </button>

          <!-- NCAA 2009 -->
          <button type="button" class="trophy-item group flex flex-col items-center w-full py-1"
                  data-trophy-title="אליפות המכללות (NCAA Division I) · 2009"
                  data-trophy-sub="צפון קרוליינה (UNC Tar Heels)"
                  data-trophy-note="השחקנית הבריטית הראשונה בהיסטוריה שזכתה באליפות המכללות בארה&quot;ב.">
            <svg viewBox="0 0 64 78" class="w-10 h-14 sm:w-11 sm:h-14"><use href="#ico-league"/></svg>
            <div class="trophy-base-shadow"></div>
            <span class="mt-1.5 text-[10px] font-mono font-bold text-neutral-200">NCAA</span>
            <span class="text-[9px] font-mono text-neutral-400">2009 · UNC</span>
          </button>
        </div>
      </div>
      <div class="cabinet-ledge"></div>

      <!-- ==================== SHELF 3: INDIVIDUAL & HONOURS ==================== -->
      <div class="cabinet-shelf relative z-10 pt-5 pb-3 px-4 sm:px-6">
        <div class="flex items-center justify-between mb-3">
          <span class="text-[10px] font-mono uppercase tracking-widest text-amber-300/80 font-bold">
            מדף תחתון · הוויטרינה האישית והמדליות
          </span>
          <span class="text-[10px] font-mono text-neutral-500">THE BEST · UEFA · FIFPRO ×9 · MBE</span>
        </div>

        <div class="grid grid-cols-3 sm:grid-cols-7 gap-2.5 sm:gap-3 items-end justify-items-center">
          <!-- The Best FIFA 2020 -->
          <button type="button" class="trophy-item group flex flex-col items-center w-full py-1"
                  data-trophy-title="The Best FIFA Women's Player · 2020"
                  data-trophy-sub="שחקנית השנה בעולם של פיפ&quot;א"
                  data-trophy-note="האנגלייה הראשונה והמגנה הראשונה בהיסטוריה שזכתה בתואר שחקנית השנה בעולם.">
            <svg viewBox="0 0 64 78" class="w-10 h-14 sm:w-11 sm:h-14"><use href="#ico-fifa"/></svg>
            <div class="trophy-base-shadow"></div>
            <span class="mt-1.5 text-[10px] font-mono font-bold text-amber-200">The Best</span>
            <span class="text-[9px] font-mono text-neutral-400">2020 · FIFA</span>
          </button>

          <!-- UEFA Player of the Year -->
          <button type="button" class="trophy-item group flex flex-col items-center w-full py-1"
                  data-trophy-title="שחקנית השנה באירופה · UEFA 2018/19"
                  data-trophy-sub="UEFA Women's Player of the Year"
                  data-trophy-note="האנגלייה הראשונה שזכתה בתואר שחקנית העונה באירופה של אופ&quot;א.">
            <svg viewBox="0 0 64 78" class="w-10 h-14 sm:w-11 sm:h-14"><use href="#ico-uefa-poty"/></svg>
            <div class="trophy-base-shadow"></div>
            <span class="mt-1.5 text-[10px] font-mono font-bold text-neutral-200">UEFA POTY</span>
            <span class="text-[9px] font-mono text-neutral-400">2018/19</span>
          </button>

          <!-- FIFPRO World 11 x9 -->
          <button type="button" class="trophy-item group flex flex-col items-center w-full py-1"
                  data-trophy-title="FIFPRO Women's World 11 · ×9 (שיא כל הזמנים)"
                  data-trophy-sub="2017, 2019, 2020, 2021, 2022, 2023, 2024, 2025, 2026"
                  data-trophy-note="שיאנית כל הזמנים בהופעות בנבחרת השנה העולמית של ארגון השחקניות.">
            <div class="relative">
              <svg viewBox="0 0 64 78" class="w-10 h-14 sm:w-11 sm:h-14"><use href="#ico-star"/></svg>
              <span class="absolute -top-1 -left-1.5 px-1.5 py-0.5 rounded-full text-[9px] font-mono font-bold bg-amber-400 text-neutral-950 shadow">×9</span>
            </div>
            <div class="trophy-base-shadow"></div>
            <span class="mt-1.5 text-[10px] font-mono font-bold text-amber-200">FIFPRO XI</span>
            <span class="text-[9px] font-mono text-emerald-300">שיא עולמי</span>
          </button>

          <!-- World Cup Medals + Silver Ball -->
          <button type="button" class="trophy-item group flex flex-col items-center w-full py-1"
                  data-trophy-title="מדליות מונדיאל וכדור הכסף"
                  data-trophy-sub="כסף (2023) · ארד (2015) · כדור הכסף (2019) · סגנית בלון ד'אור (2019)"
                  data-trophy-note="השחקנית השנייה בטיבה במונדיאל 2019 וסגנית אלופת העולם ב-2023.">
            <svg viewBox="0 0 64 78" class="w-10 h-14 sm:w-11 sm:h-14"><use href="#ico-medal"/></svg>
            <div class="trophy-base-shadow"></div>
            <span class="mt-1.5 text-[10px] font-mono font-bold text-neutral-200">מונדיאל</span>
            <span class="text-[9px] font-mono text-neutral-400">כסף · ארד</span>
          </button>

          <!-- BBC x2 -->
          <button type="button" class="trophy-item group flex flex-col items-center w-full py-1"
                  data-trophy-title="שחקנית השנה של ה-BBC · ×2"
                  data-trophy-sub="BBC Women's Footballer of the Year (2018, 2020)"
                  data-trophy-note="השחקנית האנגלייה הראשונה שזכתה בפרס הנחשב של ה-BBC, ופעמיים בתוך 3 שנים.">
            <div class="relative">
              <svg viewBox="0 0 64 78" class="w-10 h-14 sm:w-11 sm:h-14"><use href="#ico-star"/></svg>
              <span class="absolute -top-1 -left-1.5 px-1.5 py-0.5 rounded-full text-[9px] font-mono font-bold bg-amber-400 text-neutral-950 shadow">×2</span>
            </div>
            <div class="trophy-base-shadow"></div>
            <span class="mt-1.5 text-[10px] font-mono font-bold text-neutral-200">BBC POTY</span>
            <span class="text-[9px] font-mono text-neutral-400">2018 · 2020</span>
          </button>

          <!-- PFA x2 -->
          <button type="button" class="trophy-item group flex flex-col items-center w-full py-1"
                  data-trophy-title="שחקנית השנה של ה-PFA · ×2"
                  data-trophy-sub="PFA Women's Players' Player of the Year (2013/14, 2016/17)"
                  data-trophy-note="נבחרה פעמיים על ידי שחקניות הליגה האנגלית לשחקנית הטובה ב-WSL.">
            <div class="relative">
              <svg viewBox="0 0 64 78" class="w-10 h-14 sm:w-11 sm:h-14"><use href="#ico-star"/></svg>
              <span class="absolute -top-1 -left-1.5 px-1.5 py-0.5 rounded-full text-[9px] font-mono font-bold bg-amber-400 text-neutral-950 shadow">×2</span>
            </div>
            <div class="trophy-base-shadow"></div>
            <span class="mt-1.5 text-[10px] font-mono font-bold text-neutral-200">PFA POTY</span>
            <span class="text-[9px] font-mono text-neutral-400">2014 · 2017</span>
          </button>

          <!-- MBE -->
          <button type="button" class="trophy-item group flex flex-col items-center w-full py-1 col-span-3 sm:col-span-1"
                  data-trophy-title="עיטור מסדר האימפריה הבריטית (MBE) · 2023"
                  data-trophy-sub="Member of the Order of the British Empire"
                  data-trophy-note="הוענק לה במסדר השנה החדשה של המלך על תרומתה יוצאת הדופן לכדורגל.">
            <svg viewBox="0 0 64 78" class="w-10 h-14 sm:w-11 sm:h-14"><use href="#ico-mbe"/></svg>
            <div class="trophy-base-shadow"></div>
            <span class="mt-1.5 text-[10px] font-mono font-bold text-amber-200">MBE</span>
            <span class="text-[9px] font-mono text-neutral-400">2023 · עיטור</span>
          </button>
        </div>
      </div>
      <div class="cabinet-ledge"></div>

      <!-- Interactive Engraved Brass Plaque -->
      <div class="relative z-10 p-4 sm:p-5 bg-black/55">
        <div class="brass-plaque rounded-xl px-4 py-3.5 sm:px-5 sm:py-4 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-2">
          <div class="space-y-0.5">
            <div id="plaque-title" class="text-sm sm:text-base font-bold text-amber-200">
              לוסיה רוברטה טאף ברונז · 5× ליגת האלופות · 2× יורו · 9× FIFPRO World 11
            </div>
            <div id="plaque-sub" class="text-[11px] font-mono text-amber-300/80">
              ליברפול · מנצ'סטר סיטי · אולימפיק ליון · ברצלונה · צ'לסי · נבחרת אנגליה (150 הופעות)
            </div>
            <p id="plaque-note" class="text-xs text-neutral-300 pt-0.5">
              בחרו או רחפו על כל גביע בארון כדי להאיר את הפרטים, השנים והסיפור מאחוריו.
            </p>
          </div>
          <div class="shrink-0 text-[10px] font-mono uppercase tracking-widest text-amber-400/70 self-end sm:self-center">
            VERIFIED HONOURS
          </div>
        </div>
      </div>
    </div>
  </section>

  <!-- CAREER PATH & DEFINING MOMENTS -->
  <section id="lucy-career-path" class="mb-12" aria-label="מסלול הקריירה והרגעים הגדולים של לוסי ברונז">
    <div class="career-panel rounded-2xl border border-emerald-500/30 overflow-hidden text-white">
      <div class="px-5 sm:px-7 py-4 border-b border-emerald-500/20 bg-black/40 flex flex-wrap items-center justify-between gap-3">
        <div>
          <div class="text-[10px] font-mono uppercase tracking-[0.2em] text-emerald-300/90 font-bold">
            CAREER PATH & DEFINING MOMENTS · מסלול הקריירה
          </div>
          <h2 class="text-lg sm:text-xl font-bold text-white tracking-tight mt-0.5">
            מסנדרלנד עד פסגת אירופה — התחנות והרגעים של לוסי ברונז
          </h2>
        </div>
        <div class="text-[11px] font-mono text-neutral-400">
          2007 – 2026 · 7 מועדונים · 3 מדינות
        </div>
      </div>

      <div class="p-5 sm:p-7">
        <ol class="career-rail space-y-5">
          <li class="relative pr-9">
            <span class="career-node-dot absolute right-1.5 top-1.5 w-3 h-3 rounded-full bg-amber-400"></span>
            <div class="flex flex-wrap items-center gap-2 mb-1">
              <span class="text-[11px] font-mono font-bold text-amber-300">2007–2010</span>
              <span class="text-sm sm:text-base font-bold text-white">סנדרלנד & אוניברסיטת צפון קרוליינה (UNC)</span>
              <span class="px-2 py-0.5 rounded-full text-[10px] font-mono bg-amber-400/15 text-amber-200 border border-amber-400/30">אליפות NCAA</span>
            </div>
            <p class="text-xs sm:text-sm text-neutral-300 leading-relaxed">
              בגיל 17 נבחרה לשחקנית המשחק בגמר ה-FA Cup מול ארסנל, ואז טסה לארה"ב והפכה לבריטית הראשונה בהיסטוריה שזוכה באליפות המכללות (NCAA 2009) עם UNC.
            </p>
          </li>

          <li class="relative pr-9">
            <span class="career-node-dot absolute right-1.5 top-1.5 w-3 h-3 rounded-full bg-emerald-400"></span>
            <div class="flex flex-wrap items-center gap-2 mb-1">
              <span class="text-[11px] font-mono font-bold text-emerald-300">2010–2017</span>
              <span class="text-sm sm:text-base font-bold text-white">אברטון ← ליברפול ← מנצ'סטר סיטי</span>
              <span class="px-2 py-0.5 rounded-full text-[10px] font-mono bg-emerald-500/15 text-emerald-200 border border-emerald-500/30">3× WSL · 2× PFA</span>
            </div>
            <p class="text-xs sm:text-sm text-neutral-300 leading-relaxed">
              שיקמה עצמה לבד מקרע ב-ACL בגיל 20, זכתה בשתי אליפויות אנגליה רצופות בליברפול (2013, 2014) ובאליפות וגביעים בסיטי, ובמקביל התפוצצה במונדיאל 2015 בקנדה (מדליית ארד) עם שער ענק מול נורווגיה.
            </p>
          </li>

          <li class="relative pr-9">
            <span class="career-node-dot absolute right-1.5 top-1.5 w-3 h-3 rounded-full bg-amber-400"></span>
            <div class="flex flex-wrap items-center gap-2 mb-1">
              <span class="text-[11px] font-mono font-bold text-amber-300">2017–2020</span>
              <span class="text-sm sm:text-base font-bold text-white">אולימפיק ליון — שושלת שלושת הטרבלים</span>
              <span class="px-2 py-0.5 rounded-full text-[10px] font-mono bg-amber-400/15 text-amber-200 border border-amber-400/30">3× UWCL ברציפות</span>
            </div>
            <p class="text-xs sm:text-sm text-neutral-300 leading-relaxed">
              3 עונות, 3 זכיות רצופות בליגת האלופות, 3 אליפויות צרפת. נבחרה לשחקנית השנה באירופה (UEFA 2019), זכתה בכדור הכסף במונדיאל 2019 ובפרס The Best של פיפ"א ב-2020 (המגנה הראשונה אי פעם).
            </p>
          </li>

          <li class="relative pr-9">
            <span class="career-node-dot absolute right-1.5 top-1.5 w-3 h-3 rounded-full bg-emerald-400"></span>
            <div class="flex flex-wrap items-center gap-2 mb-1">
              <span class="text-[11px] font-mono font-bold text-emerald-300">2020–2024</span>
              <span class="text-sm sm:text-base font-bold text-white">חזרה לסיטי ← ברצלונה & אלופת אירופה</span>
              <span class="px-2 py-0.5 rounded-full text-[10px] font-mono bg-emerald-500/15 text-emerald-200 border border-emerald-500/30">EURO 2022 · 2× UWCL</span>
            </div>
            <p class="text-xs sm:text-sm text-neutral-300 leading-relaxed">
              הניפה את יורו 2022 בוומבלי (כולל שער בחצי הגמר מול שוודיה), והשלימה בברצלונה שתי זכיות נוספות באלופות (2023, 2024) וקוואדרופל היסטורי — תוך שהיא משחקת גם עם קרע במיניסקוס.
            </p>
          </li>

          <li class="relative pr-9">
            <span class="career-node-dot absolute right-1.5 top-1.5 w-3 h-3 rounded-full bg-amber-400"></span>
            <div class="flex flex-wrap items-center gap-2 mb-1">
              <span class="text-[11px] font-mono font-bold text-amber-300">2024–2026</span>
              <span class="text-sm sm:text-base font-bold text-white">צ'לסי, יורו 2025 עם שוק שבורה ו-150 הופעות</span>
              <span class="px-2 py-0.5 rounded-full text-[10px] font-mono bg-amber-400/15 text-amber-200 border border-amber-400/30">EURO 2025 · 150 Caps</span>
            </div>
            <p class="text-xs sm:text-sm text-neutral-300 leading-relaxed">
              זכתה בטרבל מקומי בצ'לסי (2024/25), הגנה על תואר אלופת אירופה ביורו 2025 בשוויץ כשהיא משחקת עם שוק שבורה וכובשת פנדל מכריע מול שוודיה, חשפה בפומבי את אבחנת האוטיזם וה-ADHD שלה, ועברה לתפקד גם כבלמית מובילה לקראת ברזיל 2027.
            </p>
          </li>
        </ol>
      </div>
    </div>
  </section>

  <!-- Bottom Navigation -->
  <div class="flex flex-wrap items-center justify-between gap-3 pt-4 border-t border-neutral-200 dark:border-neutral-800 text-xs font-mono">
    <a href="{{ '/world-cup/' | relative_url }}" class="inline-flex items-center gap-1.5 text-emerald-700 dark:text-emerald-400 hover:underline font-semibold">
      <span>→ חזרה לעמוד גביע העולם ברזיל 2027</span>
    </a>
    <span class="text-neutral-400">כתבות צבע · 2 מתוך 6 פתוחות</span>
  </div>

</article>

<script>
(function() {
  const items = document.querySelectorAll('#lucy-trophy-cabinet .trophy-item');
  const titleEl = document.getElementById('plaque-title');
  const subEl = document.getElementById('plaque-sub');
  const noteEl = document.getElementById('plaque-note');

  function activate(el) {
    items.forEach(function(item) { item.classList.remove('is-active'); });
    el.classList.add('is-active');
    if (titleEl) titleEl.textContent = el.getAttribute('data-trophy-title') || '';
    if (subEl) subEl.textContent = el.getAttribute('data-trophy-sub') || '';
    if (noteEl) noteEl.textContent = el.getAttribute('data-trophy-note') || '';
  }

  items.forEach(function(item) {
    item.addEventListener('mouseenter', function() { activate(item); });
    item.addEventListener('click', function() { activate(item); });
    item.addEventListener('focus', function() { activate(item); });
  });
})();
</script>
