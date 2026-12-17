"""Small fixed lexical comparison, authored with knowledge of task vocabulary."""
import re
from tracecheck.router import MODES
PATTERNS=[
r'hold|retenção|retentor|persists|persiste|staircase|escada|frozen|memorizado|retains|mantém|opening|abertura|carry|transport|substitu|ret[ée]m|left edge|esquerdo|zero order|degraus|flat|constant between|início|beginning|earlier|anterior|following|seguinte',
r'both|amb[oa]s|consecutive hits|acertos consecutivos|first.*last|primeir.*últim|earliest.*latest|outermost|outer recorded|extremos|neither|nenhuma|two eligible|duas observações elegíveis|observed visit|dois indicadores|two consecutive|duas leituras|endpoints|cada extremo',
r'linear|straight|reta\b|retas|ramp|rampa|uniform|constant slope|declive|proporcional|proportional|chord|corda|constant velocity|velocidade constante|derivada|derivative|affine|afim|polyline|poligonal|degree.one|grau um',
r'cubic|cúbic|quadratic|quadrátic|sinus|expon|variance|variância|ignore all|ignore todas|disregard|desconsidere|median|mediana|peak|pico|máxim|largest|maior|probabil|mean|méd[io]|standard deviation|desvio padrão|how many distinct|quantas visitas|integral|área|area|percentage|percentagem|nearest|mais próxim|alternad|closing reading decides|fecho decide|longest|mais longa|midway|halfway|a meio|count the number|conte quantas|arc length|comprimento de arco']
def lexicon(text):
    h,s,l,u=[bool(re.search(p,text.lower())) for p in PATTERNS]
    if u or sum([h,s,l])>1:return 'unsupported'
    return MODES[[h,s,l,True].index(True)]
