"""
╔══════════════════════════════════════════════════════════════╗
║           POMODORO APP v3.0 — Estudio Edition                ║
║  Timer · Stats · Config · Sonido · To-Do · Mini-reloj        ║
╚══════════════════════════════════════════════════════════════╝
Dependencias:
    pip install customtkinter matplotlib pillow
"""

import sys, os, json, sqlite3, datetime, threading, tkinter as tk
from tkinter import messagebox
import customtkinter as ctk
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

try:
    import winsound
    SOUND_OK = True
except ImportError:
    SOUND_OK = False

# ══════════════════════════════════════════════
#  TEMA — Azul y blanco
# ══════════════════════════════════════════════
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("dark-blue")

C_BG      = "#0d1117"
C_SURFACE = "#161b22"
C_CARD    = "#21262d"
C_ACCENT  = "#2f81f7"
C_ACCENT2 = "#388bfd"
C_GREEN   = "#3fb950"
C_TEXT    = "#e6edf3"
C_MUTED   = "#8b949e"
C_WARN    = "#d29922"
C_WHITE   = "#ffffff"
C_BORDER  = "#30363d"
C_BTN_H   = "#1f6feb"
C_RED     = "#f85149"

WIN_W, WIN_H = 540, 800
WIN_MIN_W    = 480
WIN_MIN_H    = 660

# ── Ruta base FIJA: carpeta donde está el .py ──
BASE = os.path.dirname(os.path.abspath(sys.argv[0]))
DB   = os.path.join(BASE, "pomodoro.db")
CFG  = os.path.join(BASE, "pomodoro_cfg.json")

# ══════════════════════════════════════════════
#  SONIDOS
# ══════════════════════════════════════════════
SOUNDS = {
    "Campana":  "MB_ICONASTERISK",
    "Alerta":   "MB_ICONEXCLAMATION",
    "Error":    "MB_ICONHAND",
    "Ding":     "MB_OK",
}

def play_sound(sound_key, reps=3):
    if not SOUND_OK: return
    def _play():
        code = getattr(winsound, sound_key, winsound.MB_ICONEXCLAMATION)
        import time
        for _ in range(reps):
            winsound.MessageBeep(code)
            time.sleep(0.45)
    threading.Thread(target=_play, daemon=True).start()

# ══════════════════════════════════════════════
#  365 FRASES MOTIVACIONALES — deportistas
# ══════════════════════════════════════════════
FRASES = [
    ("La disciplina es el puente entre metas y logros.", "Jim Rohn"),
    ("El dolor de hoy es la fuerza de mañana.", "Arnold Schwarzenegger"),
    ("No cuentes los días, haz que los días cuenten.", "Muhammad Ali"),
    ("El éxito es la suma de pequeños esfuerzos repetidos día tras día.", "Robert Collier"),
    ("Los campeones no se hacen en los gimnasios. Se hacen de algo que llevan dentro.", "Muhammad Ali"),
    ("El único lugar donde el éxito viene antes que el trabajo es en el diccionario.", "Vidal Sassoon"),
    ("La diferencia entre lo imposible y lo posible está en la determinación.", "Tommy Lasorda"),
    ("Si puedes soñarlo, puedes hacerlo.", "Walt Disney"),
    ("No te rindas. El comienzo siempre es lo más difícil.", "anónimo"),
    ("El talento gana partidos, pero el trabajo en equipo gana campeonatos.", "Michael Jordan"),
    ("Haz lo que tenés que hacer hasta que puedas hacer lo que querés hacer.", "Oprah Winfrey"),
    ("El éxito llega cuando la preparación y la oportunidad se encuentran.", "Bobby Unser"),
    ("La mentalidad lo es todo. Lo que pensás, te convertís.", "Muhammad Ali"),
    ("Nunca pares cuando estés cansado. Para cuando hayas terminado.", "David Goggins"),
    ("La grandeza no es un don. Es entrenamiento.", "Kobe Bryant"),
    ("Cada vez que quieras rendirte, pensá en por qué empezaste.", "anónimo"),
    ("Si no estás incómodo, no estás creciendo.", "anónimo"),
    ("El éxito no se alcanza con fuerza especial, sino con constancia.", "Samuel Johnson"),
    ("Un campeón se define por cómo se levanta cuando cae.", "Evander Holyfield"),
    ("Los que dicen que no se puede no deberían interrumpir a los que lo están haciendo.", "anónimo"),
    ("Nada en el mundo puede reemplazar la persistencia.", "Calvin Coolidge"),
    ("Soñá en grande, trabajá duro, mantente enfocado.", "anónimo"),
    ("Los ganadores nunca se rinden y los que se rinden nunca ganan.", "Vince Lombardi"),
    ("El precio del éxito es trabajo duro y dedicación.", "Vince Lombardi"),
    ("El esfuerzo que ponés es quien vas a ser.", "anónimo"),
    ("La fuerza no viene de ganar. Viene de las luchas.", "Arnold Schwarzenegger"),
    ("Hoy duele. Mañana será fortaleza.", "David Goggins"),
    ("Primero ignorarán tus esfuerzos. Luego preguntarán tu secreto.", "anónimo"),
    ("Hacé hoy lo que otros no harán. Mañana tendrás lo que otros no tendrán.", "anónimo"),
    ("La motivación te arranca. El hábito te mantiene.", "Jim Ryun"),
    ("Una sesión a la vez. Un día a la vez. Así se gana.", "anónimo"),
    ("No busques el tiempo libre. Crea el tiempo necesario.", "anónimo"),
    ("El mejor momento para empezar fue ayer. El segundo mejor es ahora.", "anónimo"),
    ("Cada pomodoro es una victoria chica. Celebrala.", "anónimo"),
    ("La excelencia no es un acto, es un hábito.", "Aristóteles"),
    ("El éxito no es definitivo, el fracaso no es fatal. Lo que cuenta es el coraje de continuar.", "Winston Churchill"),
    ("La perseverancia es la madre del éxito.", "anónimo"),
    ("Trabaja mientras ellos duermen. Aprende mientras ellos se divierten.", "anónimo"),
    ("La mente controla el cuerpo. Entrenala primero.", "anónimo"),
    ("Los límites existen solo en la mente.", "anónimo"),
    ("No importa cuán lento vayas, siempre y cuando no te detengas.", "Confucio"),
    ("El verdadero rival sos vos de ayer.", "anónimo"),
    ("Cada día es una oportunidad de ser mejor que ayer.", "anónimo"),
    ("La intensidad de hoy define los resultados de mañana.", "anónimo"),
    ("Hacé el trabajo. El talento sin trabajo no es nada.", "anónimo"),
    ("La concentración es la raíz de toda habilidad.", "Bruce Lee"),
    ("Entrena tu mente para ver lo bueno en cada situación.", "anónimo"),
    ("Un día a la vez. Un paso a la vez. Funciona.", "anónimo"),
    ("No te compares con otros. Compárate con quien eras ayer.", "Jordan Peterson"),
    ("El sacrificio de hoy es el éxito de mañana.", "anónimo"),
    ("El campeón se prepara cuando nadie mira.", "anónimo"),
    ("La disciplina es libertad.", "Jocko Willink"),
    ("Lo que no te mata te hace más fuerte.", "Friedrich Nietzsche"),
    ("El éxito es un viaje, no un destino.", "Arthur Ashe"),
    ("Quien controla su mente controla su destino.", "anónimo"),
    ("No hay ascensor al éxito. Hay que tomar las escaleras.", "anónimo"),
    ("Si no te cuesta, no te cambia.", "anónimo"),
    ("La constancia supera al talento siempre.", "anónimo"),
    ("Hacé lo difícil ahora para que la vida sea fácil después.", "Les Brown"),
    ("La diferencia entre bueno y excelente es práctica.", "anónimo"),
    ("No hay atajos a ningún lugar que valga la pena ir.", "Beverly Sills"),
    ("El trabajo duro supera al talento cuando el talento no trabaja duro.", "Tim Notke"),
    ("Concentrate en el proceso, no en el resultado.", "anónimo"),
    ("Cada repetición cuenta. Cada minuto importa.", "anónimo"),
    ("El éxito es el resultado de la preparación, el trabajo duro y el aprendizaje del fracaso.", "Colin Powell"),
    ("La única forma de crecer es salir de tu zona de confort.", "anónimo"),
    ("Sé el tipo de persona que tu yo del futuro te agradecerá.", "anónimo"),
    ("Nada se construye en un día. Pero todo se construye día a día.", "anónimo"),
    ("La grandeza es elegida, no genética.", "anónimo"),
    ("Primero formá el hábito. El hábito forma el carácter.", "anónimo"),
    ("La única derrota real es no intentarlo.", "anónimo"),
    ("El esfuerzo consistente es el secreto más aburrido del éxito.", "anónimo"),
    ("Hacé que cada sesión de estudio cuente.", "anónimo"),
    ("No necesitás ser el mejor. Necesitás ser mejor que ayer.", "anónimo"),
    ("El cerebro es un músculo. Entrenalo.", "anónimo"),
    ("La clave no es la intensidad. Es la consistencia.", "anónimo"),
    ("Cada hora de estudio es inversión en tu futuro.", "anónimo"),
    ("Si podés imaginarlo, podés alcanzarlo.", "anónimo"),
    ("La paciencia y la constancia mueven montañas.", "anónimo"),
    ("No esperes la inspiración. Ponete a trabajar y ella vendrá.", "anónimo"),
    ("El que estudia hoy manda mañana.", "anónimo"),
    ("El conocimiento es poder. El estudio es el camino.", "anónimo"),
    ("Hoy te cuesta. En seis meses te lo agradecés.", "anónimo"),
    ("Los guerreros no nacen. Se hacen en la batalla diaria.", "anónimo"),
    ("La victoria pertenece al más perseverante.", "Napoleón Bonaparte"),
    ("Sé tan bueno que no te puedan ignorar.", "Steve Martin"),
    ("Cuanto más sudo en la práctica, menos sangro en la batalla.", "Norman Schwarzkopf"),
    ("El secreto del éxito es la constancia en el propósito.", "Benjamín Disraeli"),
    ("No le tengas miedo al fracaso. Tenele miedo a no haberlo intentado.", "Michael Jordan"),
    ("Si querés algo que nunca tuviste, tenés que hacer algo que nunca hiciste.", "Thomas Jefferson"),
    ("Las mentes grandes tienen propósitos; las mentes pequeñas, deseos.", "Washington Irving"),
    ("La acción es la llave fundamental del éxito.", "Pablo Picasso"),
    ("Lo que te impide seguir adelante es lo que estás dejando atrás.", "anónimo"),
    ("El camino al éxito y el camino al fracaso son casi exactamente el mismo.", "Colin Davis"),
    ("Tu tiempo es limitado. No lo malgastes viviendo la vida de otro.", "Steve Jobs"),
    ("No hay ningún secreto del éxito. Es el resultado de la preparación, el trabajo duro y el aprendizaje de los errores.", "Colin Powell"),
    ("La fortaleza no proviene de las capacidades físicas. Proviene de una voluntad indomable.", "Mahatma Gandhi"),
    ("Si empezás hoy, en un año vas a haber empezado hace un año.", "anónimo"),
    ("Los obstáculos son esas cosas espantosas que ves cuando apartas los ojos de tu meta.", "Henry Ford"),
    ("La mente que se abre a una nueva idea nunca regresa a su tamaño original.", "Albert Einstein"),
    ("Trabaja como si no necesitaras el dinero y estudia como si no supieras nada.", "anónimo"),
    ("El éxito suele llegar a quienes están demasiado ocupados para buscarlo.", "Henry David Thoreau"),
    ("Cree que podés hacerlo y ya estás a mitad de camino.", "Theodore Roosevelt"),
    ("El único modo de hacer un gran trabajo es amar lo que hacés.", "Steve Jobs"),
    ("Cuando dudes entre estudiar y no estudiar, estudiá.", "anónimo"),
    ("No midas el esfuerzo por las horas. Medilo por los resultados.", "anónimo"),
    ("La educación es el arma más poderosa para cambiar el mundo.", "Nelson Mandela"),
    ("Aprende como si fueras a vivir para siempre.", "Mahatma Gandhi"),
    ("El conocimiento adquirido nunca te lo pueden quitar.", "anónimo"),
    ("Cada minuto de estudio es un ladrillo en el edificio de tu futuro.", "anónimo"),
    ("Empieza donde estás. Usa lo que tenés. Hacé lo que podés.", "Arthur Ashe"),
    ("La disciplina es elegir entre lo que querés ahora y lo que querés más.", "Abraham Lincoln"),
    ("Pequeños progresos diarios llevan a resultados masivos.", "anónimo"),
    ("Si el plan A no funciona, el abecedario tiene 27 letras más.", "anónimo"),
    ("La excelencia se logra con práctica constante no con golpes de suerte.", "anónimo"),
    ("Lo que vale la pena hacer vale la pena hacerlo bien.", "Philip Stanhope"),
    ("El campeón que gana dentro de la cancha primero ganó en su cabeza.", "anónimo"),
    ("Estudiar es como respirar para el que quiere llegar lejos.", "anónimo"),
    ("La preparación evita el arrepentimiento.", "anónimo"),
    ("Cada logro comienza con la decisión de intentarlo.", "anónimo"),
    ("La concentración de hoy es el resultado de mañana.", "anónimo"),
    ("Sé constante y los resultados llegarán solos.", "anónimo"),
    ("El tiempo que dedicás a aprender nunca es tiempo perdido.", "anónimo"),
    ("La pereza es el enemigo del progreso. Vencela cada día.", "anónimo"),
    ("Estudiar hoy es libertad mañana.", "anónimo"),
    ("La mente bien entrenada es tu mejor herramienta.", "anónimo"),
    ("No importa tu velocidad, lo que importa es que no pares.", "anónimo"),
    ("Si no invertís en tu educación, alguien más decidirá tu futuro.", "anónimo"),
    ("Cada día que estudiás sos mejor que ayer.", "anónimo"),
    ("El éxito tiene muchos padres. El fracaso tiene uno: la falta de esfuerzo.", "anónimo"),
    ("Un pomodoro más puede marcar la diferencia.", "anónimo"),
    ("La constancia convierte lo ordinario en extraordinario.", "anónimo"),
    ("No te subestimes. Empezaste y eso ya es mucho.", "anónimo"),
    ("Los grandes resultados vienen de grandes hábitos.", "anónimo"),
    ("Confía en el proceso. Los resultados llegan.", "anónimo"),
    ("Siempre hay tiempo para los que priorizan bien.", "anónimo"),
    ("El esfuerzo que nadie ve es el que más importa.", "anónimo"),
    ("Cada día es una nueva oportunidad de ser quien querés ser.", "anónimo"),
    ("La diferencia entre quien sos y quien querés ser es lo que hacés.", "anónimo"),
    ("Estudiar no es un sacrificio. Es una inversión.", "anónimo"),
    ("El foco de hoy construye el futuro de mañana.", "anónimo"),
    ("Quien controla su atención controla su vida.", "anónimo"),
    ("Hoy sí. Mañana también. Pasado también. Así se llega.", "anónimo"),
    ("La disciplina es el respeto que te tenés a vos mismo.", "anónimo"),
    ("Nadie que dio lo mejor de sí se arrepintió después.", "anónimo"),
    ("El esfuerzo silencioso construye los resultados más ruidosos.", "anónimo"),
    ("Haz hoy lo que tu yo del futuro te agradecerá.", "anónimo"),
    ("Aprendé sin límites. El conocimiento es el único recurso que crece al usarlo.", "anónimo"),
    ("Tus hábitos de hoy son tu destino de mañana.", "anónimo"),
    ("La vida recompensa a los que no se rinden.", "anónimo"),
    ("Sé mejor que el promedio. El promedio no te llevará donde querés ir.", "anónimo"),
    ("El único fracaso real es no aprender de los errores.", "anónimo"),
    ("Hacé lo difícil mientras otros esperan que se vuelva fácil.", "anónimo"),
    ("El trabajo duro nunca traicionó a nadie.", "anónimo"),
    ("Lo que hoy parece imposible mañana será tu rutina.", "anónimo"),
    ("Estudiá con propósito. Cada minuto cuenta.", "anónimo"),
    ("El que sabe por qué estudia, soporta cualquier cómo.", "anónimo"),
    ("La motivación te mueve. La disciplina te lleva a destino.", "anónimo"),
    ("Un pomodoro a la vez. Una página a la vez. Un día a la vez.", "anónimo"),
    ("Si ayer fue mejor que hoy, trabajá más. Si hoy fue mejor que ayer, sonreí.", "anónimo"),
    ("La mentalidad de crecimiento convierte obstáculos en escalones.", "Carol Dweck"),
    ("El mejor entrenamiento es el que hacés cuando no tenés ganas.", "anónimo"),
    ("El talento es la chispa. El trabajo duro es el combustible.", "anónimo"),
    ("No esperes las condiciones perfectas. Actúa en las condiciones que tenés.", "anónimo"),
    ("Los sueños no funcionan a menos que vos trabajes.", "John C. Maxwell"),
    ("La educación es la mejor provisión para la vejez.", "Aristóteles"),
    ("La ignorancia nunca fue mejor camino que el conocimiento.", "Galileo Galilei"),
    ("El que aprende y aprende y no practica lo que sabe, es como el que ara y ara y no siembra.", "Platón"),
    ("Invertir en conocimiento siempre paga el mejor interés.", "Benjamin Franklin"),
    ("La mente es como un paracaídas. Solo funciona si se abre.", "Frank Zappa"),
    ("El estudio es la palanca que mueve el mundo.", "anónimo"),
    ("Aprendé todo lo que puedas. Ningún conocimiento pesa.", "anónimo"),
    ("Hacé que tu pasión sea tu profesión y nunca trabajarás un día de tu vida.", "Confucio"),
    ("Si no leyés hoy, no podés liderar mañana.", "anónimo"),
    ("La curiosidad es el motor del aprendizaje.", "anónimo"),
    ("Un libro, una página, una idea puede cambiar todo.", "anónimo"),
    ("El que estudia sabe lo que otros no. Y eso nunca tiene precio.", "anónimo"),
    ("Estudiar es la forma más honesta de hacerse poderoso.", "anónimo"),
    ("No estudies para pasar el examen. Estudiá para ser alguien.", "anónimo"),
    ("Cada concepto que entendés abre una puerta nueva.", "anónimo"),
    ("Nadie puede quitarte lo que aprendiste.", "anónimo"),
    ("La sabiduría comienza con el deseo de aprender.", "Sócrates"),
    ("No hay límite para lo que podés aprender.", "anónimo"),
    ("Estudia hoy. Lidera mañana.", "anónimo"),
    ("El conocimiento es la única inversión que siempre da ganancias.", "anónimo"),
    ("El aprendizaje es un tesoro que sigue al dueño a todas partes.", "proverbio chino"),
    ("No esperes a estar listo. Empezá y ponete listo en el camino.", "anónimo"),
    ("La práctica no hace perfecto. La práctica perfecta hace perfecto.", "Vince Lombardi"),
    ("Hay dos tipos de dolor: el del esfuerzo y el del arrepentimiento. Elegí el primero.", "anónimo"),
    ("El esfuerzo de hoy es la base del triunfo de mañana.", "anónimo"),
    ("Los grandes hombres se forjan en los momentos difíciles.", "anónimo"),
    ("Lo que no logras en un día, lo logras en mil días.", "anónimo"),
    ("La tenacidad es la madre del éxito.", "Victor Hugo"),
    ("Quien persevera, alcanza.", "anónimo"),
    ("La fuerza mental supera a la física siempre.", "anónimo"),
    ("No es lo que sabés. Es lo que hacés con lo que sabés.", "anónimo"),
    ("El rendimiento es la consecuencia del compromiso.", "anónimo"),
    ("Si querés rendir al máximo, primero tenés que prepararte al máximo.", "anónimo"),
    ("Los ganadores hacen lo que los perdedores no quieren hacer.", "Gary Player"),
    ("Mientras otros piensan en empezar, vos ya empezaste.", "anónimo"),
    ("El tiempo es el recurso más valioso. No lo desperdicies.", "anónimo"),
    ("Enfocate en el proceso. Los resultados son consecuencia.", "anónimo"),
    ("Un día sin aprender es un día desperdiciado.", "Albert Einstein"),
    ("La constancia en el estudio es la clave de los grandes logros.", "anónimo"),
    ("Sé disciplinado incluso cuando nadie te mira. Especialmente cuando nadie te mira.", "anónimo"),
    ("El hábito de estudiar diario vale más que las maratones de estudio.", "anónimo"),
    ("Un poco cada día supera a mucho de vez en cuando.", "anónimo"),
    ("La rutina de estudio es tu mejor aliada.", "anónimo"),
    ("El que estudia en silencio, triunfa en voz alta.", "anónimo"),
    ("Cada sesión de foco es un paso más cerca de tu meta.", "anónimo"),
    ("Estudiá como si tu futuro dependiera de ello. Porque depende.", "anónimo"),
    ("La diferencia entre el estudiante promedio y el excelente es la disciplina.", "anónimo"),
    ("Aprovechá cada pomodoro. Son tus minutos de grandeza.", "anónimo"),
    ("El conocimiento que adquirís hoy te da ventaja mañana.", "anónimo"),
    ("Nunca es tarde para aprender. Nunca es temprano para empezar.", "anónimo"),
    ("La dedicación supera al talento cuando el talento no se dedica.", "anónimo"),
    ("El estudio transforma la incertidumbre en confianza.", "anónimo"),
    ("Cada hora de estudio es una hora de ventaja sobre tu competencia.", "anónimo"),
    ("La preparación es la diferencia entre el éxito y el fracaso.", "anónimo"),
    ("Estudiar es el entrenamiento de tu mente para los desafíos de la vida.", "anónimo"),
    ("Un estudiante comprometido supera siempre al talentoso desinteresado.", "anónimo"),
    ("La constancia en el aprendizaje construye el experto.", "anónimo"),
    ("Cada página que leés te hace más libre.", "anónimo"),
    ("El conocimiento es la única riqueza que aumenta al compartirse.", "anónimo"),
    ("La disciplina de hoy es el orgullo de mañana.", "anónimo"),
    ("No podés controlar los resultados, pero sí el esfuerzo.", "anónimo"),
    ("La mentalidad correcta lo cambia todo.", "anónimo"),
    ("Hace falta valentía para sentarse a estudiar cuando no tenés ganas.", "anónimo"),
    ("Los héroes del futuro son los estudiantes del presente.", "anónimo"),
    ("El estudio es la forma más silenciosa de hacer ruido en el futuro.", "anónimo"),
    ("Trabajá en silencio. Deja que el éxito haga el ruido.", "Frank Ocean"),
    ("Sé la razón por la que alguien más cree en el esfuerzo.", "anónimo"),
    ("El esfuerzo que nadie aplaudió hoy será el logro que todos celebren mañana.", "anónimo"),
    ("Si hoy te esforzaste, ya ganaste.", "anónimo"),
    ("La disciplina es la mejor forma de amarte a vos mismo.", "anónimo"),
    ("Estudiar con foco es una habilidad. Entrenala.", "anónimo"),
    ("No subestimes el poder de una hora de estudio profundo.", "anónimo"),
    ("El éxito no es magia. Es matemática: esfuerzo × tiempo.", "anónimo"),
    ("Construí tu futuro un pomodoro a la vez.", "anónimo"),
    ("El que estudia hoy nunca le pide permiso a nadie mañana.", "anónimo"),
    ("Tu esfuerzo de hoy es el orgullo de tu yo del futuro.", "anónimo"),
    ("Cada día que estudiás, le ganás al que no lo hizo.", "anónimo"),
    ("La mente que aprende cada día es imparable.", "anónimo"),
    ("La educación es la llave que abre todas las puertas.", "George Washington Carver"),
    ("No busques ser el más inteligente. Buscá ser el más constante.", "anónimo"),
    ("El conocimiento no ocupa lugar pero abre todos los espacios.", "anónimo"),
    ("Estudiar es la inversión con el retorno más alto que existe.", "anónimo"),
    ("Lo que aprendés en silencio lo mostrás con resultados.", "anónimo"),
    ("Cada pomodoro completado es una promesa que te cumpliste a vos mismo.", "anónimo"),
    ("La mente que no estudia se oxida. La que sí, brilla.", "anónimo"),
    ("El aprendizaje diario es el secreto de los grandes.", "anónimo"),
    ("No dejes que el cansancio decida por vos. Decidí vos.", "anónimo"),
    ("Los resultados del estudio no son inmediatos. Son inevitables.", "anónimo"),
    ("Cada concepto nuevo que dominás es un superpoder nuevo.", "anónimo"),
    ("La grandeza no se anuncia. Se construye en silencio.", "anónimo"),
    ("Sé el estudiante que en diez años te enorgullecerá haber sido.", "anónimo"),
    ("Nada define más tu futuro que cómo usás tu tiempo presente.", "anónimo"),
    ("El que aprende nunca pierde. O gana o aprende.", "anónimo"),
    ("La mejor versión de vos mismo está al otro lado del esfuerzo.", "anónimo"),
    ("Estudiar con disciplina es el acto más rebelde contra la mediocridad.", "anónimo"),
    ("Cada minuto de foco hoy es un minuto de libertad mañana.", "anónimo"),
    ("Construye tu conocimiento ladrillo a ladrillo. No hay atajos sólidos.", "anónimo"),
    ("El que no estudia hoy tendrá que obedecer mañana al que sí lo hizo.", "Peter Drucker"),
    ("La preparación es el único antídoto contra la incertidumbre.", "anónimo"),
    ("El futuro pertenece a quienes se preparan hoy.", "Malcolm X"),
    ("No hay nada que el estudio no pueda mejorar.", "anónimo"),
    ("Un cerebro bien entrenado es la mejor herramienta del mundo.", "anónimo"),
    ("Si seguís estudiando cuando no tenés ganas, vas a llegar donde otros no llegan.", "anónimo"),
    ("La perseverancia en el aprendizaje es la forma más pura de respetarse.", "anónimo"),
    ("Elegí el esfuerzo de hoy sobre el arrepentimiento de mañana.", "anónimo"),
    ("El estudio consistente rompe todas las barreras.", "anónimo"),
    ("Tu disciplina habla más alto que tus palabras.", "anónimo"),
    ("El que no estudia en su juventud, sufre en su vejez.", "anónimo"),
    ("Aprendé, crecé, mejoré. Repetí mañana.", "anónimo"),
    ("La victoria más importante es la que tenés sobre vos mismo.", "anónimo"),
    ("Concentrarte es un acto de respeto hacia tu propio tiempo.", "anónimo"),
    ("Sos capaz de más de lo que creés. Demostrátelo hoy.", "anónimo"),
    ("El aprendizaje es el único camino que siempre sube.", "anónimo"),
    ("Un estudiante serio hoy es un líder inevitable mañana.", "anónimo"),
    ("La constancia es la forma más silenciosa de brillar.", "anónimo"),
    ("Tu esfuerzo de hoy ya cuenta. Ya importa. Ya construye.", "anónimo"),
    ("Estudiar es la mejor decisión que podés tomar en este momento.", "anónimo"),
    ("Hacé que cada sesión de hoy te acerque más a quien querés ser.", "anónimo"),
]

def frase_del_dia():
    """Devuelve una frase diferente para cada día del año."""
    dia = datetime.date.today().timetuple().tm_yday  # 1-365
    idx = (dia - 1) % len(FRASES)
    return FRASES[idx]

# ══════════════════════════════════════════════
#  SISTEMA DE LOGROS
# ══════════════════════════════════════════════
LOGROS = [
    (10,  "📖 Estudiante",    "10 pomodoros completados"),
    (25,  "⭐ Dedicado",      "25 pomodoros completados"),
    (50,  "🏅 Comprometido",  "50 pomodoros completados"),
    (100, "🚀 Experto",       "100 pomodoros completados"),
    (250, "💎 Maestro",       "250 pomodoros completados"),
    (500, "👑 Leyenda",       "500 pomodoros completados"),
]

def get_total_pomodoros():
    con = sqlite3.connect(DB)
    n = con.execute(
        "SELECT COUNT(*) FROM sessions WHERE kind='foco'").fetchone()[0]
    con.close(); return n

def check_logro(total):
    """Retorna (nombre, desc) si el total coincide con un hito, sino None."""
    for req, nombre, desc in LOGROS:
        if total == req:
            return nombre, desc
    return None

# ══════════════════════════════════════════════
#  BASE DE DATOS
# ══════════════════════════════════════════════
def init_db():
    con = sqlite3.connect(DB)
    con.execute("""CREATE TABLE IF NOT EXISTS sessions(
        id       INTEGER PRIMARY KEY AUTOINCREMENT,
        started  TEXT NOT NULL,
        duration INTEGER NOT NULL,
        kind     TEXT NOT NULL
    )""")
    con.commit(); con.close()

def save_session(started, secs, kind):
    con = sqlite3.connect(DB)
    con.execute("INSERT INTO sessions VALUES(NULL,?,?,?)", (started, secs, kind))
    con.commit(); con.close()

def count_today():
    con = sqlite3.connect(DB)
    today = datetime.date.today().isoformat()
    n = con.execute(
        "SELECT COUNT(*) FROM sessions WHERE kind='foco' AND date(started)=?",
        (today,)).fetchone()[0]
    con.close(); return n

def reset_today_db():
    con = sqlite3.connect(DB)
    con.execute("DELETE FROM sessions WHERE date(started)=?",
                (datetime.date.today().isoformat(),))
    con.commit(); con.close()

# ── Stats queries ──
def get_sessions_range(days=7):
    con = sqlite3.connect(DB)
    since = (datetime.date.today() - datetime.timedelta(days=days-1)).isoformat()
    rows = con.execute(
        "SELECT date(started) as d, COUNT(*), SUM(duration) "
        "FROM sessions WHERE kind='foco' AND date(started)>=? "
        "GROUP BY d ORDER BY d", (since,)).fetchall()
    con.close(); return rows

def get_all_days():
    con = sqlite3.connect(DB)
    rows = con.execute(
        "SELECT date(started), COUNT(*), SUM(duration) "
        "FROM sessions WHERE kind='foco' "
        "GROUP BY date(started) ORDER BY date(started)").fetchall()
    con.close(); return rows

def get_hourly_distribution():
    """Cuenta sesiones por hora del día para ver pico de productividad."""
    con = sqlite3.connect(DB)
    rows = con.execute(
        "SELECT strftime('%H', started) as h, COUNT(*) "
        "FROM sessions WHERE kind='foco' "
        "GROUP BY h ORDER BY h").fetchall()
    con.close(); return rows

def get_streak():
    """Calcula racha de días consecutivos hasta hoy."""
    con = sqlite3.connect(DB)
    rows = con.execute(
        "SELECT DISTINCT date(started) FROM sessions "
        "WHERE kind='foco' ORDER BY date(started) DESC").fetchall()
    con.close()
    if not rows: return 0
    dates = [datetime.date.fromisoformat(r[0]) for r in rows]
    today = datetime.date.today()
    streak = 0
    check = today
    for d in dates:
        if d == check:
            streak += 1
            check -= datetime.timedelta(days=1)
        elif d < check:
            break
    return streak

def get_total_hours():
    con = sqlite3.connect(DB)
    total = con.execute(
        "SELECT SUM(duration) FROM sessions WHERE kind='foco'").fetchone()[0]
    con.close()
    return (total or 0) / 3600

def get_best_day():
    con = sqlite3.connect(DB)
    row = con.execute(
        "SELECT date(started), COUNT(*) as c FROM sessions "
        "WHERE kind='foco' GROUP BY date(started) ORDER BY c DESC LIMIT 1"
    ).fetchone()
    con.close()
    if not row: return None, 0
    return row[0], row[1]

# ══════════════════════════════════════════════
#  CONFIGURACIÓN
# ══════════════════════════════════════════════
DEF_CFG = {
    "foco": 25, "corto": 5, "largo": 15,
    "sound_foco":     "MB_ICONEXCLAMATION",
    "sound_descanso": "MB_ICONASTERISK",
    "mute":           False,
    "float_size":     18,
    "meta_diaria":    8,
    "panel_open":     False,
}

def load_cfg():
    if os.path.exists(CFG):
        try:
            d = json.load(open(CFG))
            for k, v in DEF_CFG.items():
                if k not in d: d[k] = v
            return d
        except Exception: pass
    return DEF_CFG.copy()

def save_cfg(c):
    json.dump(c, open(CFG, "w"))

# ══════════════════════════════════════════════
#  CICLO
# ══════════════════════════════════════════════
CYCLE    = ["foco","corto","foco","corto","foco","corto","foco","largo"]
FOCO_POS = [0, 2, 4, 6]

# ══════════════════════════════════════════════
#  APP
# ══════════════════════════════════════════════
class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        init_db()
        self.cfg      = load_cfg()
        self.tray     = None
        self.cidx     = 0
        self.running  = False
        self.paused   = False
        self.remaining= self.dur(0)
        self.total    = self.remaining
        self.started  = None
        self._job     = None
        self.n_today  = count_today()
        self._panel_open = self.cfg.get("panel_open", False)

        self.title("⏳  TIMER")
        self.geometry(f"{WIN_W}x{WIN_H}")
        self.minsize(WIN_MIN_W, WIN_MIN_H)
        self.configure(fg_color=C_BG)
        self.protocol("WM_DELETE_WINDOW", self.on_close)
        self.bind("<space>",     lambda e: self.toggle_pause())
        self.bind("<Control-h>", lambda e: self.toggle_float())

        self.build_ui()
        self.refresh()
        self.float_on = True
        self.build_float()
        self.after(600, self.ask_reset)

    # ─────────────────────────────────────────
    #  HELPERS
    # ─────────────────────────────────────────
    def dur(self, idx):
        return self.cfg[CYCLE[idx % len(CYCLE)]] * 60

    def kind(self):
        return CYCLE[self.cidx % len(CYCLE)]

    def cycle_label(self):
        pos = self.cidx % len(CYCLE)
        k   = CYCLE[pos]
        if k == "foco":   return f"🍅 Pomodoro {FOCO_POS.index(pos)+1} de 4"
        if k == "corto":  return "☕ Descanso corto"
        return "🌙 Descanso largo"

    def periodo_str(self):
        k = self.kind()
        if k == "foco":
            pos = self.cidx % len(CYCLE)
            return f"Pomodoro {FOCO_POS.index(pos)+1} de 4"
        if k == "corto": return "Descanso corto"
        return "Descanso largo"

    @staticmethod
    def fmt(s):
        m, s = divmod(max(s,0), 60)
        return f"{m:02d}:{s:02d}"

    def _key_to_label(self, key):
        for name, k in SOUNDS.items():
            if k == key: return name
        return list(SOUNDS.keys())[0]

    # ─────────────────────────────────────────
    #  UI PRINCIPAL — TabView
    # ─────────────────────────────────────────
    def build_ui(self):
        self.root_frame = ctk.CTkFrame(self, fg_color=C_BG)
        self.root_frame.pack(fill="both", expand=True)
        self.root_frame.grid_columnconfigure(0, weight=1)
        self.root_frame.grid_columnconfigure(1, weight=0)
        self.root_frame.grid_rowconfigure(0, weight=1)

        # Panel izquierdo (tabs)
        self.left = ctk.CTkFrame(self.root_frame, fg_color=C_BG)
        self.left.grid(row=0, column=0, sticky="nsew")
        self.left.grid_rowconfigure(1, weight=1)
        self.left.grid_columnconfigure(0, weight=1)

        # Header global
        self.build_header()

        # TabView
        self.tabs = ctk.CTkTabview(
            self.left,
            fg_color=C_BG,
            segmented_button_fg_color=C_CARD,
            segmented_button_selected_color=C_ACCENT,
            segmented_button_selected_hover_color=C_BTN_H,
            segmented_button_unselected_color=C_CARD,
            segmented_button_unselected_hover_color=C_SURFACE,
            text_color=C_TEXT,
            text_color_disabled=C_MUTED,
        )
        self.tabs.grid(row=1, column=0, sticky="nsew", padx=0, pady=0)

        self.tabs.add("⏱ Timer")
        self.tabs.add("📈 Stats")
        self.tabs.add("✅ Tareas")

        self.build_timer_tab()
        self.build_stats_tab()
        self.build_todo_tab()

        # Panel config derecho
        self.cfg_col = ctk.CTkFrame(
            self.root_frame, fg_color=C_SURFACE,
            corner_radius=0, width=230)
        if self._panel_open:
            self.cfg_col.grid(row=0, column=1, sticky="nsew")
        self.build_cfg_panel()

    # ─────────────────────────────────────────
    #  HEADER
    # ─────────────────────────────────────────
    def build_header(self):
        hdr = ctk.CTkFrame(self.left, fg_color=C_SURFACE, corner_radius=0)
        hdr.grid(row=0, column=0, sticky="ew")

        ctk.CTkLabel(hdr, text="⏳  TIMER",
                     font=("Consolas",16,"bold"),
                     text_color=C_ACCENT).pack(side="left", padx=14, pady=9)

        self.btn_gear = ctk.CTkButton(
            hdr, text="⚙", width=32, height=32,
            fg_color="transparent", hover_color=C_CARD,
            font=("Segoe UI",15), text_color=C_MUTED,
            command=self.toggle_cfg_panel)
        self.btn_gear.pack(side="right", padx=6)

        self.btn_mute = ctk.CTkButton(
            hdr, text="🔔", width=32, height=32,
            fg_color="transparent", hover_color=C_CARD,
            font=("Segoe UI",13), text_color=C_MUTED,
            command=self.toggle_mute)
        self.btn_mute.pack(side="right", padx=2)
        if self.cfg.get("mute"): self.btn_mute.configure(text="🔕")

        self.lbl_streak = ctk.CTkLabel(
            hdr, text=f"🔥 {get_streak()}d",
            font=("Consolas",11), text_color=C_RED)
        self.lbl_streak.pack(side="right", padx=8)

        self.lbl_hoy = ctk.CTkLabel(
            hdr, text=f"Hoy: {self.n_today} 🍅",
            font=("Consolas",11), text_color=C_WARN)
        self.lbl_hoy.pack(side="right", padx=6)

    # ─────────────────────────────────────────
    #  TAB TIMER
    # ─────────────────────────────────────────
    def build_timer_tab(self):
        t = self.tabs.tab("⏱ Timer")
        s = ctk.CTkScrollableFrame(t, fg_color=C_BG,
                                   scrollbar_button_color=C_CARD)
        s.pack(fill="both", expand=True)

        # Card timer
        card = ctk.CTkFrame(s, fg_color=C_SURFACE, corner_radius=12)
        card.pack(fill="x", padx=12, pady=(10,4))

        self.lbl_ciclo = ctk.CTkLabel(
            card, text="",
            font=("Segoe UI",13,"bold"), text_color=C_ACCENT)
        self.lbl_ciclo.pack(pady=(14,0))

        self.lbl_tiempo = ctk.CTkLabel(
            card, text="25:00",
            font=("Consolas",68,"bold"), text_color=C_WHITE)
        self.lbl_tiempo.pack()

        self.barra = ctk.CTkProgressBar(
            card, height=8, progress_color=C_ACCENT,
            fg_color=C_CARD, corner_radius=4)
        self.barra.set(0)
        self.barra.pack(fill="x", padx=20, pady=(4,0))

        self.lbl_estado = ctk.CTkLabel(
            card, text="Listo para empezar",
            font=("Segoe UI",11), text_color=C_MUTED)
        self.lbl_estado.pack(pady=(4,8))

        # Frase del día
        frase, autor = frase_del_dia()
        frase_short = frase if len(frase) <= 70 else frase[:67] + "..."
        ctk.CTkLabel(card,
                     text=f'"{frase_short}"  — {autor}',
                     font=("Segoe UI",9,"italic"),
                     text_color="#555a65",
                     wraplength=380).pack(padx=16, pady=(0,14))

        # Meta circular
        self.meta_frame = ctk.CTkFrame(s, fg_color=C_SURFACE, corner_radius=10)
        self.meta_frame.pack(fill="x", padx=12, pady=(0,4))
        self.build_meta_widget()

        # Botones
        bf = ctk.CTkFrame(s, fg_color=C_BG)
        bf.pack(pady=8)

        self.btn_ini = ctk.CTkButton(
            bf, text="▶  Iniciar", width=116,
            fg_color=C_ACCENT, hover_color=C_BTN_H,
            font=("Segoe UI",12,"bold"), command=self.start)
        self.btn_ini.grid(row=0, column=0, padx=4)

        self.btn_pau = ctk.CTkButton(
            bf, text="⏸  Pausar", width=116,
            fg_color=C_CARD, hover_color="#2d333b",
            font=("Segoe UI",12,"bold"),
            state="disabled", command=self.toggle_pause)
        self.btn_pau.grid(row=0, column=1, padx=4)

        self.btn_rst = ctk.CTkButton(
            bf, text="↺  Reiniciar etapa", width=148,
            fg_color=C_CARD, hover_color="#2d333b",
            font=("Segoe UI",12,"bold"), command=self.reset_stage)
        self.btn_rst.grid(row=0, column=2, padx=4)

    # ─────────────────────────────────────────
    #  META CIRCULAR
    # ─────────────────────────────────────────
    def build_meta_widget(self):
        for w in self.meta_frame.winfo_children():
            w.destroy()
        meta  = self.cfg["meta_diaria"]
        hecho = min(self.n_today, meta)
        ratio = hecho / max(meta, 1)

        row = ctk.CTkFrame(self.meta_frame, fg_color=C_SURFACE)
        row.pack(fill="x", padx=12, pady=8)

        sz = 54
        cv = tk.Canvas(row, width=sz, height=sz,
                       bg=C_SURFACE, highlightthickness=0)
        cv.pack(side="left", padx=(0,12))
        pad = 6
        cv.create_arc(pad,pad,sz-pad,sz-pad,
                      start=90, extent=360,
                      outline=C_CARD, width=5, style="arc")
        if ratio > 0:
            cv.create_arc(pad,pad,sz-pad,sz-pad,
                          start=90, extent=-int(360*ratio),
                          outline=C_ACCENT, width=5, style="arc")
        cv.create_text(sz//2, sz//2,
                       text=f"{hecho}/{meta}",
                       fill=C_WHITE, font=("Consolas",11,"bold"))

        info = ctk.CTkFrame(row, fg_color=C_SURFACE)
        info.pack(side="left", fill="x", expand=True)
        ctk.CTkLabel(info, text="Meta diaria",
                     font=("Segoe UI",11,"bold"),
                     text_color=C_TEXT).pack(anchor="w")
        ctk.CTkLabel(info, text=f"{int(ratio*100)}% completado — {hecho} de {meta} pomodoros",
                     font=("Segoe UI",10),
                     text_color=C_MUTED).pack(anchor="w")

    # ─────────────────────────────────────────
    #  TAB STATS
    # ─────────────────────────────────────────
    def build_stats_tab(self):
        t = self.tabs.tab("📈 Stats")
        s = ctk.CTkScrollableFrame(t, fg_color=C_BG,
                                   scrollbar_button_color=C_CARD)
        s.pack(fill="both", expand=True)

        # ── Selector de rango ──
        rng_frame = ctk.CTkFrame(s, fg_color=C_SURFACE, corner_radius=10)
        rng_frame.pack(fill="x", padx=12, pady=(10,4))

        rng_inner = ctk.CTkFrame(rng_frame, fg_color=C_SURFACE)
        rng_inner.pack(fill="x", padx=12, pady=8)
        ctk.CTkLabel(rng_inner, text="Rango:",
                     font=("Segoe UI",11), text_color=C_MUTED).pack(side="left")

        self.rng_var = tk.StringVar(value="7d")
        for val, lbl in [("7d","7 días"),("30d","30 días"),("all","Todo")]:
            ctk.CTkRadioButton(
                rng_inner, text=lbl,
                variable=self.rng_var, value=val,
                font=("Segoe UI",11), text_color=C_TEXT,
                fg_color=C_ACCENT, hover_color=C_BTN_H,
                command=self.refresh_stats
            ).pack(side="left", padx=10)

        ctk.CTkButton(rng_inner, text="↻ Actualizar",
                      width=100, height=28,
                      fg_color=C_CARD, hover_color=C_ACCENT,
                      font=("Segoe UI",10), text_color=C_TEXT,
                      command=self.refresh_stats).pack(side="right")

        # ── KPIs ──
        self.kpi_frame = ctk.CTkFrame(s, fg_color=C_BG)
        self.kpi_frame.pack(fill="x", padx=12, pady=(4,4))

        # ── Gráfico barras diario ──
        ctk.CTkLabel(s, text="📊 Pomodoros por día",
                     font=("Segoe UI",12,"bold"),
                     text_color=C_ACCENT).pack(anchor="w", padx=16, pady=(10,2))
        self.chart_daily = ctk.CTkFrame(s, fg_color=C_SURFACE, corner_radius=10)
        self.chart_daily.pack(fill="x", padx=12, pady=(0,4))

        # ── Gráfico horas del día ──
        ctk.CTkLabel(s, text="🕐 Horario más productivo",
                     font=("Segoe UI",12,"bold"),
                     text_color=C_ACCENT).pack(anchor="w", padx=16, pady=(10,2))
        self.chart_hourly = ctk.CTkFrame(s, fg_color=C_SURFACE, corner_radius=10)
        self.chart_hourly.pack(fill="x", padx=12, pady=(0,4))

        # ── Racha ──
        self.racha_frame = ctk.CTkFrame(s, fg_color=C_SURFACE, corner_radius=10)
        self.racha_frame.pack(fill="x", padx=12, pady=(4,4))

        # ── Logros ──
        ctk.CTkLabel(s, text="🏆  Logros",
                     font=("Segoe UI",12,"bold"),
                     text_color=C_ACCENT).pack(anchor="w", padx=16, pady=(14,2))
        self.logros_frame = ctk.CTkFrame(s, fg_color=C_SURFACE, corner_radius=10)
        self.logros_frame.pack(fill="x", padx=12, pady=(0,14))

        self.refresh_stats()

    def refresh_stats(self):
        self._build_kpis()
        self._draw_daily_chart()
        self._draw_hourly_chart()
        self._build_racha()
        self._build_logros()

    def _build_kpis(self):
        for w in self.kpi_frame.winfo_children():
            w.destroy()

        total_h   = get_total_hours()
        streak    = get_streak()
        best_day, best_n = get_best_day()
        rng       = self.rng_var.get()
        days      = 7 if rng=="7d" else (30 if rng=="30d" else 9999)
        rows      = get_sessions_range(days) if rng != "all" else get_all_days()
        total_n   = sum(r[1] for r in rows)
        avg_day   = total_n / max(len(rows), 1)

        kpis = [
            ("⏱ Total horas",    f"{total_h:.1f}h",    C_ACCENT),
            ("🍅 Total pomodoros",f"{sum(r[1] for r in get_all_days())}",  C_WARN),
            ("📅 Promedio/día",   f"{avg_day:.1f}",     C_GREEN),
            ("🔥 Racha actual",   f"{streak} días",     C_RED),
            ("🏆 Mejor día",      f"{best_n} 🍅",       C_ACCENT2),
        ]

        for i, (lbl, val, color) in enumerate(kpis):
            card = ctk.CTkFrame(self.kpi_frame, fg_color=C_SURFACE, corner_radius=10)
            card.grid(row=0, column=i, padx=4, pady=4, sticky="ew")
            self.kpi_frame.grid_columnconfigure(i, weight=1)
            ctk.CTkLabel(card, text=val,
                         font=("Consolas",16,"bold"),
                         text_color=color).pack(pady=(8,0))
            ctk.CTkLabel(card, text=lbl,
                         font=("Segoe UI",9),
                         text_color=C_MUTED).pack(pady=(0,8))

    def _draw_daily_chart(self):
        for w in self.chart_daily.winfo_children():
            w.destroy()

        rng  = self.rng_var.get()
        days = 7 if rng=="7d" else (30 if rng=="30d" else 9999)
        rows = get_sessions_range(days) if rng != "all" else get_all_days()

        if not rows:
            ctk.CTkLabel(self.chart_daily,
                         text="Sin datos aún. ¡Completá tu primer pomodoro!",
                         font=("Segoe UI",11), text_color=C_MUTED
                         ).pack(pady=20)
            return

        dates = [r[0] for r in rows]
        vals  = [r[1] for r in rows]
        etiq  = [d[5:] for d in dates]  # MM-DD

        figw = max(4.6, len(dates) * 0.35)
        fig, ax = plt.subplots(figsize=(figw, 2.4), facecolor=C_SURFACE)
        ax.set_facecolor(C_SURFACE)
        bars = ax.bar(etiq, vals, color=C_ACCENT, edgecolor="none", width=0.6)
        for b, v in zip(bars, vals):
            if v > 0:
                ax.text(b.get_x()+b.get_width()/2, b.get_height()+0.05,
                        str(v), ha="center", va="bottom",
                        color=C_WARN, fontsize=7, fontweight="bold")
        ax.tick_params(colors=C_MUTED, labelsize=6.5)
        ax.spines[:].set_visible(False)
        ax.yaxis.set_visible(False)
        ax.set_ylim(0, max(max(vals)+2, 5))
        for lb in ax.get_xticklabels():
            lb.set_color(C_MUTED)
            lb.set_rotation(45 if len(dates)>14 else 0)
        plt.tight_layout(pad=0.4)
        canvas = FigureCanvasTkAgg(fig, master=self.chart_daily)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="x", padx=6, pady=6)
        plt.close(fig)

    def _draw_hourly_chart(self):
        for w in self.chart_hourly.winfo_children():
            w.destroy()

        rows = get_hourly_distribution()
        if not rows:
            ctk.CTkLabel(self.chart_hourly,
                         text="Sin datos de horario aún.",
                         font=("Segoe UI",11), text_color=C_MUTED
                         ).pack(pady=20)
            return

        data  = {int(r[0]): r[1] for r in rows}
        hours = list(range(6, 24))  # 6am a 11pm
        vals  = [data.get(h, 0) for h in hours]
        etiq  = [f"{h}h" for h in hours]

        fig, ax = plt.subplots(figsize=(4.8, 1.8), facecolor=C_SURFACE)
        ax.set_facecolor(C_SURFACE)

        # Colorear el pico
        max_v = max(vals) if max(vals) > 0 else 1
        colors = [C_GREEN if v == max_v and v > 0 else C_CARD for v in vals]
        ax.bar(etiq, vals, color=colors, edgecolor="none", width=0.7)

        # Anotar la hora pico
        if max_v > 0:
            peak_h = hours[vals.index(max_v)]
            ax.annotate(f"Pico: {peak_h}:00h",
                        xy=(vals.index(max_v), max_v),
                        xytext=(vals.index(max_v), max_v+0.3),
                        ha="center", color=C_GREEN,
                        fontsize=7, fontweight="bold")

        ax.tick_params(colors=C_MUTED, labelsize=6)
        ax.spines[:].set_visible(False)
        ax.yaxis.set_visible(False)
        ax.set_ylim(0, max_v + 1.5)
        for lb in ax.get_xticklabels():
            lb.set_color(C_MUTED)
        plt.tight_layout(pad=0.3)
        canvas = FigureCanvasTkAgg(fig, master=self.chart_hourly)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="x", padx=6, pady=6)
        plt.close(fig)

    def _build_racha(self):
        for w in self.racha_frame.winfo_children():
            w.destroy()

        streak   = get_streak()
        all_days = get_all_days()
        total_d  = len(all_days)
        best_day, best_n = get_best_day()

        row = ctk.CTkFrame(self.racha_frame, fg_color=C_SURFACE)
        row.pack(fill="x", padx=12, pady=10)

        items = [
            ("🔥 Racha actual",     f"{streak} días consecutivos", C_RED),
            ("📆 Días totales",     f"{total_d} días de estudio",  C_ACCENT),
            ("🏆 Mejor día",        f"{best_day} — {best_n} 🍅" if best_day else "—", C_WARN),
        ]
        for lbl, val, color in items:
            r = ctk.CTkFrame(row, fg_color=C_CARD, corner_radius=8)
            r.pack(fill="x", pady=3)
            ctk.CTkLabel(r, text=lbl,
                         font=("Segoe UI",10), text_color=C_MUTED
                         ).pack(side="left", padx=12, pady=6)
            ctk.CTkLabel(r, text=val,
                         font=("Segoe UI",11,"bold"), text_color=color
                         ).pack(side="right", padx=12)

    # ─────────────────────────────────────────
    #  LOGROS
    # ─────────────────────────────────────────
    def _build_logros(self):
        if not hasattr(self, "logros_frame"): return
        for w in self.logros_frame.winfo_children():
            w.destroy()

        total = get_total_pomodoros()
        grid  = ctk.CTkFrame(self.logros_frame, fg_color=C_SURFACE)
        grid.pack(fill="x", padx=10, pady=10)

        for i, (req, nombre, desc) in enumerate(LOGROS):
            desbloqueado = total >= req
            col = i % 3
            row = i // 3

            card = ctk.CTkFrame(grid,
                                fg_color=C_CARD if desbloqueado else C_BG,
                                corner_radius=8,
                                border_width=1,
                                border_color="#c9a227" if desbloqueado else C_BORDER)
            card.grid(row=row, column=col, padx=5, pady=5, sticky="ew")
            grid.grid_columnconfigure(col, weight=1)

            # Icono grande
            icono = nombre.split()[0]
            color_ico = "#c9a227" if desbloqueado else C_MUTED
            ctk.CTkLabel(card, text=icono,
                         font=("Segoe UI",22),
                         text_color=color_ico).pack(pady=(8,0))

            # Nombre
            nombre_txt = " ".join(nombre.split()[1:])
            ctk.CTkLabel(card, text=nombre_txt,
                         font=("Segoe UI",10,"bold"),
                         text_color=C_WHITE if desbloqueado else C_MUTED
                         ).pack()

            # Progreso
            pct = min(total / req, 1.0)
            prog = ctk.CTkProgressBar(card, height=4,
                                      progress_color="#c9a227" if desbloqueado else C_ACCENT,
                                      fg_color=C_BORDER, corner_radius=2)
            prog.set(pct)
            prog.pack(fill="x", padx=10, pady=(4,2))

            # Texto progreso
            estado = "✔ Completado" if desbloqueado else f"{total}/{req}"
            ctk.CTkLabel(card, text=estado,
                         font=("Segoe UI",8),
                         text_color="#c9a227" if desbloqueado else C_MUTED
                         ).pack(pady=(0,8))

    # ─────────────────────────────────────────
    #  TAB TO-DO
    # ─────────────────────────────────────────
    def build_todo_tab(self):
        t = self.tabs.tab("✅ Tareas")
        s = ctk.CTkScrollableFrame(t, fg_color=C_BG,
                                   scrollbar_button_color=C_CARD)
        s.pack(fill="both", expand=True)

        add_row = ctk.CTkFrame(s, fg_color=C_SURFACE, corner_radius=10)
        add_row.pack(fill="x", padx=12, pady=(10,4))

        inner = ctk.CTkFrame(add_row, fg_color=C_SURFACE)
        inner.pack(fill="x", padx=10, pady=10)

        self.entry = ctk.CTkEntry(
            inner, placeholder_text="Nueva tarea...",
            fg_color=C_CARD, border_color=C_BORDER,
            text_color=C_WHITE, font=("Segoe UI",12))
        self.entry.pack(side="left", fill="x", expand=True, padx=(0,8))
        self.entry.bind("<Return>", lambda e: self.add_task())

        ctk.CTkButton(inner, text="+", width=34, height=32,
                      fg_color=C_ACCENT, hover_color=C_BTN_H,
                      font=("Segoe UI",15,"bold"),
                      command=self.add_task).pack(side="left")

        self.lbl_tasks_count = ctk.CTkLabel(
            s, text="0 / 0 tareas completadas",
            font=("Segoe UI",10), text_color=C_MUTED)
        self.lbl_tasks_count.pack(anchor="w", padx=16, pady=(2,4))

        self.todo_list = ctk.CTkScrollableFrame(
            s, fg_color=C_BG, height=380,
            scrollbar_button_color=C_CARD)
        self.todo_list.pack(fill="x", padx=12, pady=(0,12))
        self.tasks = []

    def add_task(self):
        txt = self.entry.get().strip()
        if not txt: return
        self.entry.delete(0, "end")

        row = ctk.CTkFrame(self.todo_list, fg_color=C_SURFACE, corner_radius=8)
        row.pack(fill="x", pady=3, padx=2)

        var  = tk.BooleanVar(value=False)
        task = {"frame": row, "lbl": None, "var": var}

        def toggle():
            f = ("Segoe UI",11,"overstrike") if var.get() else ("Segoe UI",11)
            c = C_MUTED if var.get() else C_TEXT
            task["lbl"].configure(font=f, text_color=c)
            self._update_task_count()

        ctk.CTkCheckBox(row, text="", variable=var,
                        checkbox_width=16, checkbox_height=16,
                        fg_color=C_ACCENT, hover_color=C_BTN_H,
                        command=toggle, width=26
                        ).pack(side="left", padx=(10,4), pady=8)

        lbl = ctk.CTkLabel(row, text=txt,
                           font=("Segoe UI",11),
                           text_color=C_TEXT, anchor="w")
        lbl.pack(side="left", fill="x", expand=True, padx=4)
        task["lbl"] = lbl

        def delete():
            row.destroy()
            if task in self.tasks: self.tasks.remove(task)
            self._update_task_count()

        ctk.CTkButton(row, text="🗑", width=26, height=26,
                      fg_color="transparent", hover_color=C_CARD,
                      text_color=C_MUTED, font=("Segoe UI",12),
                      command=delete).pack(side="right", padx=6)

        self.tasks.append(task)
        self._update_task_count()

    def _update_task_count(self):
        total = len(self.tasks)
        done  = sum(1 for t in self.tasks if t["var"].get())
        self.lbl_tasks_count.configure(
            text=f"{done} / {total} tareas completadas")

    # ─────────────────────────────────────────
    #  PANEL CONFIG DERECHO
    # ─────────────────────────────────────────
    def build_cfg_panel(self):
        p = self.cfg_col
        for w in p.winfo_children(): w.destroy()

        hdr = ctk.CTkFrame(p, fg_color=C_CARD, corner_radius=0)
        hdr.pack(fill="x")
        ctk.CTkLabel(hdr, text="⚙  Configuración",
                     font=("Segoe UI",12,"bold"),
                     text_color=C_ACCENT).pack(side="left", padx=12, pady=10)
        ctk.CTkButton(hdr, text="✕", width=28, height=28,
                      fg_color="transparent", hover_color=C_SURFACE,
                      font=("Segoe UI",12), text_color=C_MUTED,
                      command=self.toggle_cfg_panel).pack(side="right", padx=6)

        scroll = ctk.CTkScrollableFrame(p, fg_color=C_SURFACE,
                                        scrollbar_button_color=C_CARD)
        scroll.pack(fill="both", expand=True)

        def section(txt):
            ctk.CTkLabel(scroll, text=txt,
                         font=("Segoe UI",9,"bold"),
                         text_color=C_MUTED).pack(anchor="w", padx=10, pady=(12,2))
            ctk.CTkFrame(scroll, fg_color=C_BORDER, height=1).pack(fill="x", padx=10)

        # ── TIEMPOS ──
        section("TIEMPOS")
        self.cfg_time_vars = {}
        for label, key, mn, mx in [
            ("Foco (min)",     "foco",  1, 90),
            ("Corto (min)",    "corto", 1, 30),
            ("Largo (min)",    "largo", 1, 60),
        ]:
            f = ctk.CTkFrame(scroll, fg_color=C_SURFACE)
            f.pack(fill="x", padx=10, pady=4)
            ctk.CTkLabel(f, text=label, font=("Segoe UI",10),
                         text_color=C_TEXT).pack(anchor="w")
            row = ctk.CTkFrame(f, fg_color=C_SURFACE)
            row.pack(fill="x")
            var = tk.IntVar(value=self.cfg[key])
            self.cfg_time_vars[key] = var

            sl = ctk.CTkSlider(row, from_=mn, to=mx, variable=var,
                               fg_color=C_CARD, progress_color=C_ACCENT,
                               button_color=C_ACCENT, button_hover_color=C_BTN_H,
                               width=120)
            sl.pack(side="left", padx=(0,6))

            ent = ctk.CTkEntry(row, textvariable=var, width=44,
                               fg_color=C_CARD, border_color=C_BORDER,
                               text_color=C_WHITE, font=("Consolas",11),
                               justify="center")
            ent.pack(side="left")

            def on_chg(v, k=key):
                try:
                    val = int(float(v))
                    self.cfg[k] = val
                    save_cfg(self.cfg)
                    if not self.running:
                        self.remaining = self.dur(self.cidx)
                        self.total = self.remaining
                        self.refresh()
                except Exception: pass

            sl.configure(command=on_chg)
            ent.bind("<Return>",   lambda e, k=key: on_chg(self.cfg_time_vars[k].get(), k))
            ent.bind("<FocusOut>", lambda e, k=key: on_chg(self.cfg_time_vars[k].get(), k))

        # ── SONIDOS ──
        section("SONIDOS")

        mute_row = ctk.CTkFrame(scroll, fg_color=C_SURFACE)
        mute_row.pack(fill="x", padx=10, pady=(6,4))
        ctk.CTkLabel(mute_row, text="Silenciar todo",
                     font=("Segoe UI",10), text_color=C_TEXT).pack(side="left")
        self.mute_switch = ctk.CTkSwitch(
            mute_row, text="", width=40, progress_color=C_ACCENT,
            command=self.on_mute_toggle)
        self.mute_switch.pack(side="right")
        if self.cfg.get("mute"): self.mute_switch.select()

        for which, cfg_key, label in [
            ("foco",     "sound_foco",     "Al terminar FOCO:"),
            ("descanso", "sound_descanso", "Al terminar DESCANSO:"),
        ]:
            ctk.CTkLabel(scroll, text=label,
                         font=("Segoe UI",9), text_color=C_MUTED
                         ).pack(anchor="w", padx=10, pady=(8,2))
            var = tk.StringVar(value=self._key_to_label(self.cfg[cfg_key]))
            setattr(self, f"sound_{which}_var", var)
            for name in SOUNDS:
                r = ctk.CTkFrame(scroll, fg_color=C_SURFACE)
                r.pack(fill="x", padx=10, pady=1)
                ctk.CTkRadioButton(
                    r, text=name, variable=var, value=name,
                    font=("Segoe UI",9), text_color=C_TEXT,
                    fg_color=C_ACCENT, hover_color=C_BTN_H,
                    command=lambda n=name, k=cfg_key: self.on_sound_change(k, n)
                ).pack(side="left")
                ctk.CTkButton(
                    r, text="▶", width=24, height=20,
                    fg_color=C_CARD, hover_color=C_ACCENT,
                    font=("Segoe UI",9), text_color=C_MUTED,
                    command=lambda n=name: play_sound(SOUNDS[n], 1)
                ).pack(side="right", padx=2)

        # ── MINI RELOJ ──
        section("MINI-RELOJ")
        ctk.CTkLabel(scroll, text="Tamaño texto",
                     font=("Segoe UI",10), text_color=C_TEXT
                     ).pack(anchor="w", padx=10, pady=(8,2))
        sz_row = ctk.CTkFrame(scroll, fg_color=C_SURFACE)
        sz_row.pack(fill="x", padx=10, pady=2)
        self.float_size_var = tk.StringVar(value=str(self.cfg["float_size"]))
        for sz, lbl in [(18,"Normal"),(22,"Mediano"),(28,"Grande")]:
            ctk.CTkRadioButton(
                sz_row, text=lbl,
                variable=self.float_size_var, value=str(sz),
                font=("Segoe UI",9), text_color=C_TEXT,
                fg_color=C_ACCENT, hover_color=C_BTN_H,
                command=lambda s=sz: self.on_float_size(s)
            ).pack(side="left", padx=4)

        # ── META DIARIA ──
        section("META DIARIA")
        meta_row = ctk.CTkFrame(scroll, fg_color=C_SURFACE)
        meta_row.pack(fill="x", padx=10, pady=(6,4))
        ctk.CTkLabel(meta_row, text="Pomodoros/día",
                     font=("Segoe UI",10), text_color=C_TEXT).pack(anchor="w")
        mc = ctk.CTkFrame(meta_row, fg_color=C_SURFACE)
        mc.pack(fill="x")
        self.meta_var = tk.IntVar(value=self.cfg["meta_diaria"])
        ctk.CTkSlider(mc, from_=1, to=20, variable=self.meta_var,
                      fg_color=C_CARD, progress_color=C_ACCENT,
                      button_color=C_ACCENT, button_hover_color=C_BTN_H,
                      width=120, command=self.on_meta_change).pack(side="left", padx=(0,6))
        ctk.CTkEntry(mc, textvariable=self.meta_var, width=44,
                     fg_color=C_CARD, border_color=C_BORDER,
                     text_color=C_WHITE, font=("Consolas",11),
                     justify="center").pack(side="left")

    def toggle_cfg_panel(self):
        self._panel_open = not self._panel_open
        if self._panel_open:
            self.cfg_col.grid(row=0, column=1, sticky="nsew")
        else:
            self.cfg_col.grid_remove()
        self.cfg["panel_open"] = self._panel_open
        save_cfg(self.cfg)

    def toggle_mute(self):
        self.cfg["mute"] = not self.cfg.get("mute", False)
        save_cfg(self.cfg)
        self.btn_mute.configure(text="🔕" if self.cfg["mute"] else "🔔")

    def on_mute_toggle(self):
        self.cfg["mute"] = not self.cfg.get("mute", False)
        save_cfg(self.cfg)
        self.btn_mute.configure(text="🔕" if self.cfg["mute"] else "🔔")

    def on_sound_change(self, cfg_key, name):
        self.cfg[cfg_key] = SOUNDS[name]
        save_cfg(self.cfg)

    def on_float_size(self, sz):
        self.cfg["float_size"] = sz
        save_cfg(self.cfg)
        if hasattr(self, "float_lbl"):
            self.float_lbl.configure(font=("Consolas", sz, "bold"))
            self._pos_float()

    def on_meta_change(self, v):
        try:
            self.cfg["meta_diaria"] = int(float(v))
            save_cfg(self.cfg)
            self.build_meta_widget()
        except Exception: pass

    # ─────────────────────────────────────────
    #  TIMER
    # ─────────────────────────────────────────
    def start(self):
        if self.running: return
        self.running  = True
        self.paused   = False
        self.started  = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.btn_ini.configure(state="disabled")
        self.btn_pau.configure(state="normal")
        self.lbl_estado.configure(text="▶ En curso…")
        self.tick()

    def tick(self):
        if not self.running or self.paused: return
        if self.remaining > 0:
            self.remaining -= 1
            self.refresh()
            self._job = self.after(1000, self.tick)
        else:
            self.done()

    def done(self):
        k = self.kind()
        if k == "foco":
            save_session(self.started, self.dur(self.cidx), "foco")
            self.n_today += 1
            self.lbl_hoy.configure(text=f"Hoy: {self.n_today} 🍅")
            self.lbl_streak.configure(text=f"🔥 {get_streak()}d")
            self.build_meta_widget()
            if self.tabs.get() == "📈 Stats":
                self.refresh_stats()

            # ── Toast con estadística rápida ──
            total_hoy_min = self.n_today * self.cfg["foco"]
            pos = self.cidx % len(CYCLE)
            pomo_num = FOCO_POS.index(pos) + 1 if pos in FOCO_POS else 1
            self.after(200, lambda: self.show_toast(
                f"✔ Pomodoro {pomo_num} de 4 completado",
                f"Llevás {self.n_today} 🍅 hoy — {total_hoy_min} min de foco",
                color=C_ACCENT, duracion=4000
            ))

            # ── Verificar logro ──
            total = get_total_pomodoros()
            logro = check_logro(total)
            if logro:
                nombre, desc = logro
                play_sound(self.cfg.get("sound_foco","MB_ICONEXCLAMATION"), 3)
                self.after(600, lambda n=nombre, d=desc: self.show_logro(n, d))
                # Refrescar sección logros en stats
                self.after(800, self._build_logros)

        if not self.cfg.get("mute", False):
            sk = self.cfg["sound_foco"] if k=="foco" else self.cfg["sound_descanso"]
            play_sound(sk, 3)

        # Toast descanso
        if k != "foco":
            prox = "foco" if k in ("corto","largo") else "descanso"
            self.after(200, lambda: self.show_toast(
                "☕ Descanso terminado" if k != "foco" else "✔ Foco completado",
                "¡A concentrarse! El próximo pomodoro arranca en 1 segundo.",
                color=C_GREEN, duracion=3000
            ))

        self.cidx    += 1
        self.running  = False
        self.paused   = False
        self.remaining= self.dur(self.cidx)
        self.total    = self.remaining
        self.refresh()
        self.lbl_estado.configure(text="✔ Completado — siguiente en 1s…")
        self.btn_ini.configure(state="normal")
        self.btn_pau.configure(state="disabled", text="⏸  Pausar")
        self.after(1500, self.start)

    def toggle_pause(self):
        if not self.running: return
        self.paused = not self.paused
        if self.paused:
            self.btn_pau.configure(text="▶  Reanudar")
            self.lbl_estado.configure(text="⏸ Pausado")
        else:
            self.btn_pau.configure(text="⏸  Pausar")
            self.lbl_estado.configure(text="▶ En curso…")
            self.tick()

    def reset_stage(self):
        self.running = False
        self.paused  = False
        if self._job:
            self.after_cancel(self._job)
            self._job = None
        self.remaining = self.dur(self.cidx)
        self.total     = self.remaining
        self.refresh()
        self.lbl_estado.configure(text="↺ Etapa reiniciada")
        self.btn_ini.configure(state="normal")
        self.btn_pau.configure(state="disabled", text="⏸  Pausar")

    # ─────────────────────────────────────────
    #  REFRESH
    # ─────────────────────────────────────────
    def refresh(self):
        t = self.fmt(self.remaining)
        self.lbl_tiempo.configure(text=t)
        self.lbl_ciclo.configure(text=self.cycle_label())
        self.barra.set(1.0 - self.remaining / max(self.total, 1))
        if hasattr(self, "float_lbl"):
            self.float_lbl.configure(text=t)
        if hasattr(self, "float_periodo"):
            self.float_periodo.configure(text=self.periodo_str())

    # ─────────────────────────────────────────
    #  MINI RELOJ
    # ─────────────────────────────────────────
    def build_float(self):
        BG = "#111111"
        fw = tk.Toplevel(self)
        fw.overrideredirect(True)
        fw.attributes("-topmost", True)
        fw.attributes("-alpha", 0.93)
        fw.configure(bg=BG)
        self.float_win = fw
        self._float_bg = BG

        sz = self.cfg.get("float_size", 18)

        # ── Layout: frame izquierdo (tiempo+periodo) | separador | frame derecho (frase)
        outer = tk.Frame(fw, bg=BG, padx=10, pady=8)
        outer.pack(fill="both", expand=True)

        # Izquierda
        left = tk.Frame(outer, bg=BG)
        left.pack(side="left", fill="y")

        self.float_lbl = tk.Label(left,
                                  text=self.fmt(self.remaining),
                                  font=("Consolas", sz, "bold"),
                                  fg=C_WHITE, bg=BG, anchor="center")
        self.float_lbl.pack()

        self.float_periodo = tk.Label(left,
                                      text=self.periodo_str(),
                                      font=("Segoe UI", 9, "bold"),
                                      fg=C_ACCENT, bg=BG, anchor="center")
        self.float_periodo.pack()

        # Separador vertical
        sep = tk.Frame(outer, bg="#2a2a2a", width=1)
        sep.pack(side="left", fill="y", padx=(10,10))

        # Derecha — frase del día
        right = tk.Frame(outer, bg=BG)
        right.pack(side="left", fill="both", expand=True)

        frase, autor = frase_del_dia()
        # Truncar frase si es muy larga
        frase_short = frase if len(frase) <= 60 else frase[:57] + "..."

        self.float_frase = tk.Label(right,
                                    text=f'"{frase_short}"',
                                    font=("Segoe UI", 8),
                                    fg="#8b949e", bg=BG,
                                    wraplength=160,
                                    justify="left",
                                    anchor="w")
        self.float_frase.pack(anchor="w")

        self.float_autor = tk.Label(right,
                                    text=f"— {autor}",
                                    font=("Segoe UI", 7),
                                    fg="#555555", bg=BG,
                                    anchor="w")
        self.float_autor.pack(anchor="w")

        self._pos_float()

    def _pos_float(self):
        try:
            sw = self.winfo_screenwidth()
            sh = self.winfo_screenheight()
            # 340x70 — rectangular, sobre el reloj de Windows
            self.float_win.geometry(f"340x70+{sw-348}+{sh-118}")
        except Exception: pass

    def toggle_float(self):
        self.float_on = not self.float_on
        if self.float_on: self.float_win.deiconify()
        else: self.float_win.withdraw()

    # ─────────────────────────────────────────
    #  NOTIFICACIÓN TOAST — al terminar timer
    # ─────────────────────────────────────────
    def show_toast(self, titulo, mensaje, color=C_ACCENT, duracion=4000):
        """Ventana flotante que aparece arriba a la derecha y desaparece sola."""
        BG = "#161b22"
        toast = tk.Toplevel(self)
        toast.overrideredirect(True)
        toast.attributes("-topmost", True)
        toast.attributes("-alpha", 0.0)
        toast.configure(bg=BG)

        sw = self.winfo_screenwidth()
        W, H = 300, 70
        toast.geometry(f"{W}x{H}+{sw - W - 20}+20")

        # Borde de color
        border = tk.Frame(toast, bg=color, width=4)
        border.pack(side="left", fill="y")

        body = tk.Frame(toast, bg=BG, padx=10, pady=8)
        body.pack(side="left", fill="both", expand=True)

        tk.Label(body, text=titulo,
                 font=("Segoe UI", 10, "bold"),
                 fg=color, bg=BG, anchor="w").pack(anchor="w")
        tk.Label(body, text=mensaje,
                 font=("Segoe UI", 9),
                 fg="#8b949e", bg=BG, anchor="w",
                 wraplength=260, justify="left").pack(anchor="w")

        # Fade in
        def fade_in(alpha=0.0):
            alpha = min(alpha + 0.08, 0.95)
            try: toast.attributes("-alpha", alpha)
            except Exception: return
            if alpha < 0.95:
                toast.after(20, lambda: fade_in(alpha))

        # Fade out y destruir
        def fade_out(alpha=0.95):
            alpha = max(alpha - 0.08, 0.0)
            try: toast.attributes("-alpha", alpha)
            except Exception: return
            if alpha > 0:
                toast.after(20, lambda: fade_out(alpha))
            else:
                try: toast.destroy()
                except Exception: pass

        fade_in()
        toast.after(duracion, fade_out)

    # ─────────────────────────────────────────
    #  NOTIFICACIÓN LOGRO — borde dorado
    # ─────────────────────────────────────────
    def show_logro(self, nombre, desc):
        """Toast dorado especial para logros desbloqueados."""
        BG    = "#111111"
        GOLD  = "#c9a227"
        toast = tk.Toplevel(self)
        toast.overrideredirect(True)
        toast.attributes("-topmost", True)
        toast.attributes("-alpha", 0.0)
        toast.configure(bg=GOLD)  # borde dorado exterior

        sw = self.winfo_screenwidth()
        W, H = 300, 80
        toast.geometry(f"{W}x{H}+{sw - W - 20}+20")

        inner = tk.Frame(toast, bg=BG, padx=2, pady=2)
        inner.pack(fill="both", expand=True, padx=2, pady=2)

        tk.Label(inner, text="🏆 ¡Logro desbloqueado!",
                 font=("Segoe UI", 9, "bold"),
                 fg=GOLD, bg=BG).pack(anchor="w", padx=10, pady=(6,0))
        tk.Label(inner, text=nombre,
                 font=("Segoe UI", 13, "bold"),
                 fg="#ffffff", bg=BG).pack(anchor="w", padx=10)
        tk.Label(inner, text=desc,
                 font=("Segoe UI", 8),
                 fg="#8b8070", bg=BG).pack(anchor="w", padx=10, pady=(0,6))

        def fade_in(a=0.0):
            a = min(a + 0.07, 0.96)
            try: toast.attributes("-alpha", a)
            except Exception: return
            if a < 0.96: toast.after(20, lambda: fade_in(a))

        def fade_out(a=0.96):
            a = max(a - 0.06, 0.0)
            try: toast.attributes("-alpha", a)
            except Exception: return
            if a > 0: toast.after(25, lambda: fade_out(a))
            else:
                try: toast.destroy()
                except Exception: pass

        fade_in()
        toast.after(5000, fade_out)

    # ─────────────────────────────────────────
    #  RESET DIARIO
    # ─────────────────────────────────────────
    def ask_reset(self):
        if self.n_today > 0:
            if messagebox.askyesno("Nuevo día",
                    f"Tenés {self.n_today} 🍅 de hoy.\n¿Resetear el contador del día?"):
                reset_today_db()
                self.n_today = 0
                self.lbl_hoy.configure(text="Hoy: 0 🍅")
                self.build_meta_widget()
                self.refresh_stats()

    # ─────────────────────────────────────────
    #  CIERRE
    # ─────────────────────────────────────────
    def on_close(self):
        if self.running:
            if not messagebox.askyesno("¿Cerrar?",
                    "Hay una sesión en curso.\n¿Seguro que querés cerrar?"):
                return
        try: self.float_win.destroy()
        except Exception: pass
        self.destroy()

# ══════════════════════════════════════════════
if __name__ == "__main__":
    app = App()
    app.mainloop()
