#!/usr/bin/env python3
"""SlideLab: small local classroom server; Python 3.9+, standard library only."""
import argparse, datetime as dt, hmac, json, os, re, secrets, sqlite3, threading, time, unicodedata
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from http.cookies import SimpleCookie
from urllib.parse import urlsplit
BASE=Path(__file__).resolve().parent
BANK=json.loads('[{"id":"q01","topic":"Основные понятия","type":"single","title":"Что такое компьютерная презентация?","opts":["Набор связанных по смыслу слайдов для наглядного представления информации","Один текстовый документ с настройками печати","Коллекция несвязанных изображений","Таблица для автоматических вычислений"],"key":0,"ex":"Презентация объединяет слайды в логичный рассказ для аудитории."},{"id":"q02","topic":"Основные понятия","type":"multi","title":"Какие объекты можно разместить на слайде?","opts":["Текст и заголовки","Изображения и диаграммы","Аудио и видео","Панель миниатюр редактора как обязательный объект слайда"],"key":[0,1,2],"ex":"Слайды могут содержать разные информационные объекты. Панель миниатюр — часть интерфейса редактора, а не обязательный объект слайда."},{"id":"q03","topic":"Устройство слайда","type":"single","title":"За что отвечает макет слайда?","opts":["За продолжительность показа всей презентации","За расположение областей для заголовка, текста и других объектов","За имя и расширение файла","За порядок эффектов анимации"],"key":1,"ex":"Макет определяет расположение заполнителей. Цвета и шрифты относятся к оформлению."},{"id":"q04","topic":"Устройство слайда","type":"tf","title":"Гиперссылка в презентации может вести на другой слайд.","opts":["Верно","Неверно"],"key":0,"ex":"С помощью гиперссылки можно организовать переход к другому слайду, файлу или веб-странице."},{"id":"q05","topic":"Этапы создания","type":"order","title":"Восстанови порядок этапов создания презентации.","items":["Монтаж","Репетиция","Планирование","Создание и редактирование слайдов"],"key":[2,3,0,1],"ex":"Сначала определяют замысел и сценарий, затем создают слайды, настраивают показ при монтаже и проводят репетицию."},{"id":"q06","topic":"Этапы создания","type":"match","title":"Соедини этап работы с его действием.","rows":["Планирование","Создание и редактирование","Монтаж","Репетиция"],"opts":["Проверить выступление и время","Подготовить сценарий и определить цель","Настроить переходы и анимацию","Добавить текст, рисунки и оформить слайды"],"key":[1,3,2,0],"ex":"У каждого этапа своя задача: сценарий, наполнение, настройка показа и пробное выступление."},{"id":"q07","topic":"Оформление","type":"single","title":"Какой слайд лучше подходит для устного выступления о воде?","visual":"compare","opts":["Слайд А — длинный абзац на пёстром фоне","Слайд Б — короткие тезисы на спокойном контрастном фоне"],"key":1,"ex":"На слайде Б информация читается легче, а короткие тезисы оставляют место для устного пояснения."},{"id":"q08","topic":"Оформление","type":"multi","title":"Какие решения помогают сделать презентацию понятной?","opts":["Выделять одну основную мысль на слайде","Использовать читаемый контраст текста и фона","Менять шрифт и цвет каждого предложения ради разнообразия","Поддерживать единый стиль оформления"],"key":[0,1,3],"ex":"Краткость, контраст и единство стиля помогают сосредоточиться на смысле. Излишнее разнообразие отвлекает."},{"id":"q09","topic":"LibreOffice Impress","type":"single","title":"Как быстро добавить новый слайд в LibreOffice Impress?","opts":["Ctrl + S","Ctrl + K","Ctrl + M","F5"],"key":2,"ex":"Ctrl + M добавляет слайд. Ctrl + S сохраняет файл, Ctrl + K открывает гиперссылку, F5 запускает показ."},{"id":"q10","topic":"LibreOffice Impress","type":"match","title":"Сопоставь клавишу или сочетание клавиш с операцией.","rows":["Ctrl + S","Ctrl + K","F5","Esc"],"opts":["Завершить показ","Запустить показ с первого слайда","Сохранить презентацию","Добавить гиперссылку"],"key":[2,3,1,0],"ex":"Эти команды помогают сохранять работу, создавать ссылки и управлять демонстрацией."},{"id":"q11","topic":"LibreOffice Impress","type":"single","title":"В каком формате Impress обычно сохраняет редактируемую презентацию?","opts":[".pdf",".png",".odt",".odp"],"key":3,"ex":".odp — основной формат презентаций Impress. PDF используют для просмотра, PNG — для изображений, ODT — для текстовых документов."},{"id":"q12","topic":"LibreOffice Impress","type":"single","title":"Ты хочешь поменять местами два слайда. Как это сделать?","opts":["Изменить размер шрифта на обоих слайдах","Перетащить миниатюру в панели слайдов или сортировщике","Добавить к обоим слайдам гиперссылки","Экспортировать презентацию в PDF"],"key":1,"ex":"Перетаскивание миниатюр в панели слайдов или сортировщике изменяет их порядок."},{"id":"q13","topic":"Анимация и переходы","type":"match","title":"Определи, к какому виду эффектов относится каждое действие.","rows":["Появление отдельной картинки","Растворение при смене слайда","Выделение заголовка внутри слайда","Сдвиг при смене одного слайда другим"],"opts":["Анимация объекта","Переход между слайдами"],"key":[0,1,0,1],"ex":"Анимация применяется к отдельным объектам, а переход — к смене целых слайдов."},{"id":"q14","topic":"Анимация и переходы","type":"tf","title":"Чем больше эффектов анимации на каждом слайде, тем понятнее презентация для зрителя.","opts":["Верно","Неверно"],"key":1,"ex":"Эффекты нужны для пояснения содержания. Избыточная анимация может мешать восприятию."},{"id":"q15","topic":"Подготовка к выступлению","type":"multi","title":"Что нужно проверить перед выступлением с презентацией?","opts":["Работают ли ссылки, переходы и медиа","Указаны ли источники и исправлены ли ошибки","Отрепетировано ли выступление и сохранён ли файл","Одинаково ли много текста на каждом слайде"],"key":[0,1,2],"ex":"Перед показом проверяют содержание, оформление, техническую работу и готовность выступающего. Одинаковый объём текста не требуется."}]\n')

def timestamp(): return dt.datetime.now(dt.timezone.utc).isoformat()
def iso(s):
    if not isinstance(s,str): raise ValueError('date')
    d=dt.datetime.fromisoformat(s.replace('Z','+00:00'))
    if not d.tzinfo: raise ValueError('timezone')
    return d.astimezone(dt.timezone.utc).isoformat()
def grade(n): return 5 if n>=13 else 4 if n>=11 else 3 if n>=8 else 2
def integer(a): return type(a) is int
def describe(q,a):
    kind=q['type']
    if kind=='match': return '; '.join(f"{label} — {q['opts'][a[i]] if i<len(a or []) and integer(a[i]) else 'нет ответа'}" for i,label in enumerate(q['rows']))
    if a is None or a==[]: return 'Нет ответа'
    if kind=='order': return ' → '.join(q['items'][i] for i in a)
    if kind=='multi': return '; '.join(q['opts'][i] for i in a)
    return q['opts'][a]
def clean_name(s):
    if not isinstance(s,str): raise ValueError('name')
    return ' '.join(unicodedata.normalize('NFKC',s).translate(str.maketrans('‐‑–—','----')).split())
def name_key(s): return clean_name(s).lower().replace('ё','е')
def student_name(r):
    first=clean_name(r.get('firstName')); last=clean_name(r.get('lastName'))
    for v in (first,last):
        if not 1<=len(v)<=40 or not all(p.isalpha() for p in re.split(r"[- ’']",v)): raise ValueError('name')
    return first,last,first+' '+last
def normalize(r, imported=False):
    if not isinstance(r,dict) or r.get('schemaVersion')!=1 or r.get('testVersion')!='slidelab-test-v1': raise ValueError('version')
    ident=r.get('attemptId'); first,last,student=student_name(r)
    if not isinstance(ident,str) or not re.fullmatch(r'[A-Za-z0-9_-]{1,100}',ident): raise ValueError('id')
    raw=r.get('details'); duration=r.get('durationSeconds')
    if not isinstance(raw,list) or len(raw)!=len(BANK) or not integer(duration) or not 0<=duration<=864000: raise ValueError('details')
    answers={d['questionId']:d.get('answer') for d in raw if isinstance(d,dict)}
    if set(answers)!=set(q['id'] for q in BANK): raise ValueError('questions')
    details=[]; answered=0
    for q in BANK:
        a=answers[q['id']]; k=q['key']; typ=q['type']; complete=False
        if a is not None:
            if typ in ('multi','match','order'):
                size=len(q['items'] if typ=='order' else q['opts']); limit=len(q['rows']) if typ=='match' else size
                if not isinstance(a,list) or len(a)>limit or any(not (typ=='match' and x is None) and (not integer(x) or not 0<=x<size) for x in a): raise ValueError('answer')
                if typ in ('order','multi') and len(set(a))!=len(a): raise ValueError('duplicate')
                complete=(len(a)==limit if typ=='order' else len(a)==limit and all(integer(x) for x in a) if typ=='match' else bool(a))
            else:
                if not integer(a) or not 0<=a<len(q['opts']): raise ValueError('answer')
                complete=True
        correct=bool(complete and (set(a)==set(k) if typ=='multi' else a==k)); answered+=int(complete)
        details.append(dict(questionId=q['id'],topic=q['topic'],question=q['title'],answer=a,answerText=describe(q,a),correctAnswer=describe(q,k),correct=correct,points=int(correct)))
    score=sum(d['points'] for d in details)
    return dict(schemaVersion=1,testVersion='slidelab-test-v1',attemptId=ident,student=student,firstName=first,lastName=last,startedAt=iso(r['startedAt']),submittedAt=iso(r['submittedAt']) if imported else timestamp(),durationSeconds=duration,score=score,maxScore=15,percent=round(score/15*100),grade=grade(score),answered=answered,details=details)

class Server(ThreadingHTTPServer):
    daemon_threads=True
    def __init__(self,addr,pin,db):
        super().__init__(addr,Handler); self.pin=pin; self.db=db; self.sessions={};self.failures={};self.lock=threading.Lock()
        with sqlite3.connect(db) as c:c.execute('CREATE TABLE IF NOT EXISTS results (id TEXT PRIMARY KEY, payload TEXT NOT NULL)')
    def completed(self,student):
        with sqlite3.connect(self.db) as c:
            return any(name_key(json.loads(row[0])['student'])==name_key(student) for row in c.execute('SELECT payload FROM results'))
    def add(self,r):
        # Lock the database before checking identity, including concurrent requests.
        with sqlite3.connect(self.db,timeout=10) as c:
            c.execute('BEGIN IMMEDIATE')
            for row in c.execute('SELECT id,payload FROM results'):
                old=json.loads(row[1]); same=name_key(old['student'])==name_key(r['student'])
                if row[0]==r['attemptId']:
                    return 'same' if same and [d.get('answer') for d in old['details']]==[d.get('answer') for d in r['details']] else 'duplicate'
                if same:return 'duplicate'
            c.execute('INSERT INTO results VALUES (?,?)',(r['attemptId'],json.dumps(r,ensure_ascii=False)))
            return 'added' 
    def results(self):
        with sqlite3.connect(self.db) as c:return [json.loads(row[0]) for row in c.execute('SELECT payload FROM results')]
class Handler(BaseHTTPRequestHandler):
    def respond(self,status,body,typ='application/json; charset=utf-8',cookie=None):
        if not isinstance(body,bytes):body=json.dumps(body,ensure_ascii=False).encode()
        self.send_response(status);self.send_header('Content-Type',typ);self.send_header('Content-Length',str(len(body)));self.send_header('Cache-Control','no-store');self.send_header('X-Content-Type-Options','nosniff');self.send_header('Referrer-Policy','no-referrer');self.send_header('X-Frame-Options','DENY')
        if cookie:self.send_header('Set-Cookie',cookie)
        self.end_headers();self.wfile.write(body)
    def token(self):
        try:
            c=SimpleCookie(self.headers.get('Cookie',''));return c['slidelab_session'].value if 'slidelab_session' in c else ''
        except Exception:return ''
    def auth(self):
        with self.server.lock:return self.server.sessions.get(self.token(),0)>time.time()
    def require(self):
        if self.auth():return True
        self.respond(401,{'error':'Требуется вход в кабинет'});return False
    def data(self):
        if self.headers.get_content_type()!='application/json':raise ValueError('type')
        n=int(self.headers.get('Content-Length','0'))
        if not 0<n<=200000:raise ValueError('length')
        return json.loads(self.rfile.read(n))
    def do_GET(self):
        path=urlsplit(self.path).path
        if path=='/api/status':self.respond(200,{'app':'slidelab'});return
        if path=='/api/results':
            if self.require():self.respond(200,{'results':self.server.results()})
            return
        name={'/':'index.html','/index.html':'index.html','/test.html':'test.html','/teacher.html':'teacher.html'}.get(path)
        if name:self.respond(200,(BASE/name).read_bytes(),'text/html; charset=utf-8')
        else:self.respond(404,{'error':'Страница не найдена'})
    def do_POST(self):
        path=urlsplit(self.path).path
        # No cross-origin writes, including login and logout.
        origin=self.headers.get('Origin')
        if origin and origin!='http://'+self.headers.get('Host',''):
            self.respond(403,{'error':'Недопустимый источник запроса'});return
        if path=='/api/login':
            try:pin=self.data().get('pin','')
            except Exception:self.respond(400,{'error':'Некорректный запрос'});return
            ip=self.client_address[0]; now=time.time()
            with self.server.lock:
                recent=[v for v in self.server.failures.get(ip,[]) if now-v<300]
                if len(recent)>=5:status=429;body={'error':'Слишком много попыток. Повторите через 5 минут.'};cookie=None
                elif isinstance(pin,str) and hmac.compare_digest(pin,self.server.pin):
                    self.server.failures.pop(ip,None);self.server.sessions={k:v for k,v in self.server.sessions.items() if v>now};token=secrets.token_urlsafe(32);self.server.sessions[token]=now+8*3600;status=200;body={'ok':True};cookie=f'slidelab_session={token}; HttpOnly; SameSite=Strict; Path=/; Max-Age=28800'
                else:recent.append(now);self.server.failures[ip]=recent;status=401;body={'error':'Неверный код доступа'};cookie=None
            self.respond(status,body,cookie=cookie);return
        if path=='/api/logout':
            with self.server.lock:self.server.sessions.pop(self.token(),None)
            self.respond(200,{'ok':True},cookie='slidelab_session=; HttpOnly; SameSite=Strict; Path=/; Max-Age=0');return
        if path=='/api/check-student':
            try: _,_,student=student_name(self.data()); completed=self.server.completed(student)
            except (ValueError,TypeError,AttributeError): self.respond(400,{'error':'Некорректное имя или фамилия'});return
            self.respond(200,{'completed':completed});return
        if path in ('/api/results','/api/import'):
            if path=='/api/import' and not self.require():return
            try:r=normalize(self.data(),path=='/api/import');added=self.server.add(r)
            except (ValueError,TypeError,KeyError,AttributeError,IndexError,OverflowError):self.respond(400,{'error':'Некорректный результат тестирования'});return
            if added=='duplicate' and path=='/api/results':self.respond(409,{'error':'Тест уже сдан. Повторная сдача недоступна.'});return
            self.respond(200,{'added':added=='added','accepted':added in ('added','same')});return
        self.respond(404,{'error':'Не найдено'})

def main():
    p=argparse.ArgumentParser(description='СлайдЛаб — локальный учебный сервер')
    p.add_argument('--host',default='127.0.0.1');p.add_argument('--port',type=int,default=8000);p.add_argument('--pin',default=os.environ.get('SLIDELAB_PIN','4827'));p.add_argument('--db',default=str(BASE/'slidelab.sqlite3'));a=p.parse_args()
    if not re.fullmatch('[0-9]{4}',a.pin):p.error('Код должен состоять из четырёх цифр')
    s=Server((a.host,a.port),a.pin,a.db); print(f'СлайдЛаб: http://{a.host}:{a.port}/',flush=True)
    print('Используйте только доверенную локальную сеть; не публикуйте сервер в Интернете.',flush=True)
    try:s.serve_forever()
    except KeyboardInterrupt:pass
    finally:s.server_close()
if __name__=='__main__':main()
