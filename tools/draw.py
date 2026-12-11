#!/usr/bin/env python3
"""Deterministic 16:9 SVG illustrations; no external assets. Pillow checks text bounds."""
from pathlib import Path
from html import escape
from PIL import ImageFont
from functools import lru_cache
import re
OUT=Path(__file__).resolve().parents[1]/'images'
OUT.mkdir(exist_ok=True)
C={'blue':'#D8E9FC','purple':'#E9DDFB','yellow':'#FFE5B5','green':'#CDEEE2','gray':'#E8EDF2','red':'#FFDBD8','white':'#FFFFFF','ink':'#142D42','line':'#8BA3B9','dark':'#12283B'}
@lru_cache(None)
def font(size,bold=False,mono=False):
    if mono:
        return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono'+('-Bold' if bold else '')+'.ttf',size)
    return ImageFont.truetype('/usr/share/fonts/truetype/open-sans/OpenSans-'+('Bold' if bold else 'Regular')+'.ttf',size)

class Slide:
    def __init__(self,id,title,sub,tag):
        self.id=id; self.a=['<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="720" viewBox="0 0 1280 720"><defs><marker id="arr" markerUnits="userSpaceOnUse" markerWidth="15" markerHeight="12" refX="15" refY="6" orient="auto"><path d="M0 0L15 6L0 12Z" fill="#526F8D"/></marker></defs>']
        self.rect(0,0,1280,720,'#F7F9FC',0,False); self.rect(0,0,1280,10,'#166AB3',0,False); self.rect(0,10,12,710,'#166AB3',0,False)
        self.txt(48,49,tag.upper(),19,True,color='#166AB3'); self.txt(48,102,title,40,True,maxw=1184); self.txt(48,145,sub,23,maxw=1184)
    def rect(self,x,y,w,h,c='white',r=14,stroke=True):
        assert 0<=x<=1280-w and 0<=y<=720-h,(self.id,x,y,w,h)
        self.a.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{C.get(c,c)}" stroke="{C["line"] if stroke else "none"}" stroke-width="2"/>')
    def txt(self,x,y,t,s=26,b=False,mono=False,anchor='start',color=None,maxw=None):
        w=font(s,b,mono).getlength(t)
        if maxw is not None:
            while w>maxw and s>18:
                s-=1; w=font(s,b,mono).getlength(t)
            assert w<=maxw,(self.id,t,w,maxw)
        left=x-w/2 if anchor=='middle' else x-w if anchor=='end' else x
        assert left>=0 and left+w<=1280 and 0<=y-s and y+8<=720,(self.id,t,x,y,w)
        family='DejaVu Sans Mono, monospace' if mono else 'Open Sans, sans-serif'; weight='700' if b else '400'
        content=escape(t)
        if mono and color in ('#E7F1FB','#FFFFFF'):
            # Syntax colors preserve the fixed-width font and original character widths.
            pat=r'(#[^\n]*|//[^\n]*|"[^"\n]*"|\b(?:a[0-7]|t[0-6]|s[0-9]+|sp|ra|zero|pc|ecall|jalr|jal|ret|li|la|addi|add|sub|lbu|sb|ld|sd|beq|bne|asm|volatile|register|__NR_\w+)\b|\b(?:0x[0-9a-fA-F]+|[0-9]+)\b)'
            pieces=[]; prev=0
            for m in re.finditer(pat,t):
                pieces.append(escape(t[prev:m.start()])); v=m.group(); col='#92A9B7' if v.startswith(('#','//')) and not v.startswith('#include') else '#FBD38D' if v.startswith('"') or v[0].isdigit() else '#8DD9F8'
                pieces.append(f'<tspan fill="{col}">{escape(v)}</tspan>');prev=m.end()
            pieces.append(escape(t[prev:]));content=''.join(pieces)
        if not mono:
            # Open Sans lacks two arrow glyphs; explicit fallback avoids empty boxes in Cairo.
            for ch in ('←','→'):
                content=content.replace(ch,f'<tspan font-family="DejaVu Sans">{ch}</tspan>')
        self.a.append(f'<text xml:space="preserve" x="{x}" y="{y}" font-family="{family}" font-size="{s}" font-weight="{weight}" text-anchor="{anchor}" fill="{color or C["ink"]}">{content}</text>')
    def lines(self,x,y,lines,s=25,step=36,b=False,mono=False,maxw=None,color=None):
        for i,t in enumerate(lines):self.txt(x,y+i*step,t,s,b,mono,maxw=maxw,color=color)
    def arrow(self,x,y,x2,y2):
        self.a.append(f'<path d="M{x} {y} L{x2} {y2}" stroke="#526F8D" stroke-width="3.5" fill="none" marker-end="url(#arr)"/>')
    def path(self,pts):
        self.a.append('<polyline points="'+' '.join(f'{x},{y}' for x,y in pts)+'" fill="none" stroke="#526F8D" stroke-width="3.5" marker-end="url(#arr)"/>')
    def card(self,x,y,w,h,title,lines,c='blue',mono=False):
        self.rect(x,y,w,h,c); self.rect(x+10,y+13,5,30,{'blue':'#166AB3','purple':'#7447B5','yellow':'#BD7912','green':'#17876F','gray':'#687E90','red':'#B94040'}.get(c,'#68849B'),2,False); self.txt(x+24,y+40,title,28,True,maxw=w-44)
        for i,t in enumerate(lines):
            iscode=(mono and not re.search(r'[А-Яа-яЁё]',t)) or bool(re.match(r'^(?:[ats][0-9]+|ra|sp|pc|fd|buf|count|msg|s0|s1|errno|[A-Z_]{2,})\s*(?:=|←|→|:|\(|[+−])|^(?:read|write|brk|puts|syscall|exit_group|printf|sizeof|call|ecall|ret|gcc|asm|li|la|add|addi|lbu|sb|ld|sd|csrr|sret|qemu-riscv64|strace)\s*(?:\(| |$)|^\.[a-z]+(?:\s|$)',t))
            self.txt(x+20,y+79+i*34,t,24,False,iscode,maxw=w-40)
        assert y+79+(len(lines)-1)*34 < y+h-12,(self.id,title)
    def cells(self,x,y,values,colors=None,w=76,h=65,labels=None):
        for i,v in enumerate(values):
            c=colors[i] if colors else 'blue'; self.rect(x+i*w,y,w,h,c,0); self.txt(x+i*w+w/2,y+41,str(v),25,True,True,'middle',maxw=w-6)
            if labels:self.txt(x+i*w+w/2,y-10,labels[i],17,False,True,'middle',maxw=w-4)
    def foot(self,t):
        self.rect(48,617,1184,63,'#E5EEF7',10,False); self.rect(48,617,7,63,'#166AB3',2,False); self.txt(70,657,t,23,True,maxw=1140)
    def end(self):
        self.a.append('</svg>'); (OUT/(self.id+'.svg')).write_text('\n'.join(self.a))

def flow(id,title,sub,tag,items,foot):
    s=Slide(id,title,sub,tag); n=len(items); w=(1184-(n-1)*42)//n; y=245
    for i,(t,l,c) in enumerate(items):
        x=48+i*(w+42); s.card(x,y,w,250,t,l,c)
        if i<n-1:s.arrow(x+w+3,y+125,x+w+38,y+125)
    s.foot(foot); s.end()
def compare(id,title,sub,tag,left,right,foot):
    s=Slide(id,title,sub,tag); s.card(48,208,572,354,*left); s.card(660,208,572,354,*right); s.foot(foot);s.end()
def codeflow(id,title,sub,tag,code,side,foot):
    s=Slide(id,title,sub,tag); s.rect(48,190,594,388,'dark'); s.lines(74,232,code,25,37,mono=True,color='#E7F1FB',maxw=545); s.card(690,190,542,388,*side); s.arrow(646,385,685,385);s.foot(foot);s.end()
# High-level roadmap: two goals, not a list of individual system calls.
s=Slide('01-roadmap','Маршрут двух семинаров','От понимания интерфейса ОС к его самостоятельному применению','Два семинара')
for x,num,title,items,result,c in [
    (48,'Семинар 1','Как обратиться к ядру', ['Зачем нужна операционная система','Как программа запрашивает её услуги'], 'Программа без стандартной библиотеки','blue'),
    (712,'Семинар 2','Как применять системные вызовы', ['Обработка данных и работа с памятью','Связь системных вызовов с языком C'], 'Самостоятельное использование услуг ОС','purple')]:
    w=520
    s.rect(x,210,w,350,c,18)
    s.txt(x+24,251,num,22,True,color='#166AB3')
    s.txt(x+24,300,title,30,True,maxw=w-48)
    for i,t in enumerate(items):
        y=347+i*53
        s.rect(x+24,y-18,8,8,'#166AB3',3,False)
        s.txt(x+44,y,t,23,maxw=w-68)
    s.rect(x+20,458,w-40,78,'green',10)
    s.txt(x+36,482,'Результат',17,True,color='#176C55')
    s.txt(x+36,512,result,22,True,maxw=w-72)
s.txt(640,342,'Тот же',19,True,anchor='middle')
s.txt(640,366,'интерфейс',19,True,anchor='middle')
s.arrow(574,388,706,388)
s.foot('Сначала разбираемся, как работает обращение к ОС. Затем используем этот механизм для разных задач.');s.end()
# Introduce the two approaches before showing a particular bare-metal device.
s=Slide('02-bare-metal','Два способа управлять устройствами','Программа может работать без ОС или обращаться к её ядру','Теория')
for x,title,c in [(48,'Без операционной системы','yellow'),(660,'Под управлением ОС','blue')]:
    s.rect(x,190,572,380,c);s.txt(x+24,230,title,28,True,maxw=524)
    s.rect(x+52,254,468,68,'white');s.txt(x+286,295,'Программа',27,True,anchor='middle')
    s.rect(x+52,476,468,65,'green');s.txt(x+286,516,'Устройство',27,True,anchor='middle')
    if x==48:
        s.arrow(x+286,326,x+286,472)
        s.txt(x+306,385,'Прямое управление',20,True,maxw=240)
        s.txt(x+306,411,'без ядра ОС',20,maxw=240)
    else:
        s.rect(x+52,363,468,72,'purple');s.txt(x+286,406,'Ядро ОС',27,True,anchor='middle')
        s.arrow(x+286,326,x+286,359);s.arrow(x+286,439,x+286,472)
        s.txt(x+307,349,'Запрос к ОС',19,True,maxw=220)
        s.txt(x+307,460,'Управление',19,True,maxw=220)
s.foot('Bare metal — первый способ; Linux — второй. Далее рассмотрим Arduino как пример первого.');s.end()
# Entry into the handler: introduced only after the general trap mechanism.
s=Slide('03-trap','Trap: управляемый вход в ядро','Пример: приложение запрашивает запись строки в stdout','Механизм системного вызова')
s.rect(48,188,1184,164,'blue');s.txt(70,223,'Пользовательский режим · код приложения',25,True)
s.card(76,240,502,90,'1. Подготовить запрос',[],'white')
s.rect(730,245,446,78,'dark',10);s.txt(755,294,'ecall',33,True,True,color='#E7F1FB')
s.txt(909,291,'2. Запросить услугу',22,True,color='#FFFFFF');s.arrow(584,285,724,285)
s.rect(48,385,1184,197,'purple');s.txt(70,419,'Привилегированный режим · код ядра',25,True)
s.card(76,444,500,118,'4. Обработчик ядра',['Проверяет и обслуживает запрос'],'green')
s.card(730,444,446,118,'3. Аппаратный вход',['CPU меняет режим и PC'],'white')
s.arrow(953,329,953,437);s.txt(974,373,'trap',21,True,True);s.arrow(724,502,582,502)
s.foot('ecall — разрешённая инструкция, но адрес обработчика задаёт ядро, а не приложение.');s.end()
# This comparison belongs between the call syscall and direct ecall examples.
s=Slide('04-call-ecall','call и ecall — разные механизмы','Мы заменяем вызов обёртки libc прямым системным вызовом','От обёртки к ecall')
for x,title,c,lines,regs in [(48,'Было: call syscall','blue',['Обычный вызов функции libc','Обёртка сама выполняет ecall'],'ra ← адрес возврата'),(660,'Стало: ecall','purple',['Сразу передаём запрос ядру','Возврат через механизм trap'],'ra не изменяется')]:
    s.rect(x,190,572,388,c);s.txt(x+22,231,title,28,True,maxw=528)
    s.rect(x+22,251,528,65,'dark',8);s.txt(x+42,292,'call syscall' if x==48 else 'ecall',29,True,True,color='#E7F1FB')
    s.lines(x+22,357,lines,24,38,maxw=528)
    s.rect(x+22,435,528,105,'white',10);s.txt(x+42,468,'Что происходит с ra?',22,True);s.txt(x+42,507,regs,26,True,True,maxw=486)
s.foot('Поэтому в прямом варианте не нужен кадр для ra; аргументы теперь передаём по syscall ABI.');s.end()
# Build/execute the first diagnostic program; no unrelated libc concepts required.
s=Slide('06-build','Как получить исполняемый ELF','Первый опыт: проверить запрещённую инструкцию на RV64','Практика · сборка')
for x,w,t,ls,c in [(48,354,'Исходный код',['demos/00_privilege.S','Инструкции RISC-V'],'blue'),(463,354,'Кросс-компилятор',['riscv64-linux-gnu-gcc','Ассемблирование + линковка'],'purple'),(878,354,'Исполняемый ELF',['build/00_privilege','Машинный код RV64'],'green')]:
    s.card(x,212,w,208,t,ls,c,True)
s.arrow(408,316,457,316);s.arrow(823,316,872,316)
s.rect(48,454,1184,122,'dark',12);s.txt(72,490,'Команда из корня проекта',22,True,color='#FFFFFF');s.txt(72,538,'make build/00_privilege',32,True,True,color='#E7F1FB');s.txt(680,538,'Makefile вызывает GCC',24,True,color='#FFFFFF')
s.foot('ELF содержит код целевой архитектуры. Следующий шаг — исполнить его на хосте AArch64.');s.end()
s=Slide('05-environments','Как работает qemu-riscv64','Получили ELF RISC-V, но наш компьютер работает на AArch64','Практика · запуск')
s.card(48,207,350,240,'Гостевая программа',['RISC-V ELF','csrr / ecall','Машинный код RV64'],'blue',True)
s.card(464,207,350,240,'qemu-riscv64',['Исполняет инструкции','Обнаруживает запреты','Обслуживает запросы'],'purple',True)
s.card(880,207,352,240,'Linux хоста',['Процесс QEMU','Реальный ввод-вывод','Доставка сигналов'],'green')
s.arrow(404,326,458,326);s.arrow(820,326,874,326)
s.rect(48,477,1184,99,'dark',10);s.txt(70,511,'Запускаем наш ELF',21,True,color='#FFFFFF');s.txt(70,550,'qemu-riscv64 build/00_privilege',29,True,True,color='#E7F1FB')
s.foot('Отдельного гостевого ядра нет: наблюдаем эффект запрета и ABI, а не аппаратную смену режима.');s.end()
flow('07-puts','puts: удобство высокого уровня','Что скрывается за одной строкой C','Вывод',[('Программа',['puts(str)','строка до NUL'],'blue'),('libc / stdio',['Длина','Добавить LF','Буферизация'],'yellow'),('Ядро',['write','fd + адрес','+ длина'],'purple'),('stdout',['Hello, world!','и перевод строки'],'green')],'Один вызов puts не обязан соответствовать одному write; буфер может сбрасываться позже.')
codeflow('08-trace','Системные вызовы можно увидеть','Пример характерных строк qemu-riscv64 -strace (сокращённо)','Вывод',['brk(NULL) = ...','...','write(1,0x...,14) = 14','exit_group(0)'],('Что читаем',['brk: runtime запрашивает память','write: fd 1, адрес, 14 байт','результат 14 — записано 14','exit_group: статус 0'],'blue'),'Адреса и стартовые вызовы зависят от сборки; stdout и трасса могут перемешаться.')
# memory bytes
s=Slide('09-string','Строка в памяти: 14 байт, не 15','Адреса растут вверх; LF — перевод строки, NUL — терминатор C','Вывод')
vals=['H','e','l','l','o',',','SP','w','o','r','l','d','!','LF','NUL'];x=260;y=185;h=27
for i in range(14,-1,-1):
    yy=y+(14-i)*h;s.rect(x,yy,220,h,'gray' if i==14 else 'green' if i==13 else 'blue',0);s.txt(x-12,yy+20,f'str+{i:02d}',18,False,True,'end');s.txt(x+110,yy+20,vals[i],19,True,True,'middle')
s.arrow(510,590,510,190);s.card(600,214,632,340,'Длина в байтах',['sizeof(str) = 15','LF = 0x0A (10)','NUL = 0x00 (0)','write(1, str, 14)','NUL не передаём'],'yellow',True);s.foot('Каждый прямоугольник — один байт; write не ищет NUL. str — адрес нижней ячейки.');s.end()
s=Slide('10-fd','Дескриптор: маленькое число, а не адрес','Три стандартных потока — независимые привязки','Вывод')
s.rect(460,204,360,360,'blue');s.txt(640,245,'Таблица fd процесса',25,True,anchor='middle');
for i,(fd,label,c) in enumerate([(0,'stdin','blue'),(1,'stdout','green'),(2,'stderr','yellow')]):
    y=268+i*92;s.rect(482,y,316,72,c,8);s.txt(510,y+45,str(fd),32,True,True);s.txt(577,y+45,label,26,True,True)
s.card(48,268,310,116,'Источник',['файл / pipe / ввод'],'white');s.arrow(365,304,475,304)
s.card(922,350,310,116,'Результат',['файл / pipe / экран'],'green');s.arrow(805,396,915,396)
s.card(922,476,310,116,'Диагностика',['например, терминал'],'yellow');s.path([(805,488),(866,488),(866,534),(915,534)])
s.foot('Оболочка может перенаправить fd 0, 1, 2 независимо друг от друга.');s.end()
codeflow('11-write-c','write: три аргумента, один результат','C-обёртка write(fd, buf, count) из <unistd.h>','Вывод',['write(1, str, 14);','','fd    = 1','buf   = &str[0]','count = 14'],('Что делает ядро',['Берёт байты из памяти','Передаёт их в stdout','Возвращает число байт','При ошибке libc: -1 + errno'],'green'),'Указатель buf — адрес; count — число байтов, не число символов Unicode.')
s=Slide('12-syscall-wrapper','syscall(64, …) и прямой ecall','Одинаковый запрос write, разная раскладка аргументов','Вывод')
s.txt(48,207,'ABI функции C: call syscall',26,True);s.txt(815,207,'ABI ядра: ecall',26,True)
# Four tracks, no crossing: labels are carried in color and arrows to matching slots.
for i,(r,v,c) in enumerate([('a0','64 · номер','purple'),('a1','1 · fd','yellow'),('a2','p · адрес','blue'),('a3','14 · длина','blue')]):
    y=235+i*78;s.rect(48,y,385,65,c,7);s.txt(70,y+42,r,27,True,True);s.txt(165,y+42,v,25,True)
for i,(r,v,c) in enumerate([('a7','64 · номер','purple'),('a0','1 · fd','yellow'),('a1','p · адрес','blue'),('a2','14 · длина','blue')]):
    y=235+i*78;s.rect(847,y,385,65,c,7);s.txt(869,y+42,r,27,True,True);s.txt(964,y+42,v,25,True)
    s.arrow(441,y+32,839,y+32)
s.rect(513,235,254,299,'white');s.txt(640,345,'libc',30,True,anchor='middle');s.txt(640,385,'переставляет',23,anchor='middle');s.txt(640,420,'аргументы',23,anchor='middle');s.foot('syscall — обёртка libc. Она также преобразует отрицательные коды ошибки в -1 + errno.');s.end()
# register view
s=Slide('13-ecall-registers','write: регистры до и после ecall','Пример успешной записи всей строки','Вывод')
s.txt(48,210,'До',30,True);s.txt(742,210,'После',30,True)
for i,(r,b,a,c) in enumerate([('a7','64','64','purple'),('a0','1','14','yellow'),('a1','&msg','&msg','blue'),('a2','14','14','blue'),('ra','адрес возврата','тот же адрес','gray')]):
    y=230+i*66;s.rect(48,y,490,58,c,7);s.rect(742,y,490,58,'green' if r=='a0' else c,7);s.txt(68,y+38,r,25,True,True);s.txt(168,y+38,b,25,True,True,maxw=340);s.txt(762,y+38,r,25,True,True);s.txt(862,y+38,a,25,True,True,maxw=340)
    s.arrow(546,y+29,734,y+29)
s.rect(577,289,126,70,'white');s.txt(640,332,'ecall',24,True,True,'middle');s.foot('Linux RV64: номер в a7, до 6 аргументов в a0–a5, результат в a0.');s.end()
s=Slide('14-entry','main или _start: откуда начинается программа','В предыдущих семинарах мы использовали CRT','Вывод')
for x,t,c,rows in [(48,'С libc','blue',[('ELF entry → _start','yellow'),('CRT вызывает main','purple'),('main выполняет ret','blue'),('CRT завершает процесс','green')]),(660,'Без libc','green',[('ELF entry → наш _start','yellow'),('ecall write','purple'),('ecall exit_group','green')])]:
    s.rect(x,190,572,380,c);s.txt(x+20,229,t,28,True)
    for i,(text,fc) in enumerate(rows):
        y=248+i*77;s.rect(x+32,y,508,55,fc,8);s.txt(x+286,y+36,text,25,True,anchor='middle')
        if i<len(rows)-1:s.arrow(x+286,y+56,x+286,y+73)
    if x==660:s.txt(x+286,526,'Нет вызывающего → ret нельзя',23,True,anchor='middle')
s.foot('Для _start: -nostdlib -static -no-pie -Wl,-e,_start. Для main: обычная компоновка.');s.end()
codeflow('15-preprocess','Почему файл называется .S?','GCC пропускает .S через C-препроцессор, .s — нет','Вывод',['#include <asm/unistd.h>','li a7, __NR_write','ecall'],('После gcc -E',['li a7, 64','ecall','','Номер берётся из заголовков','целевой системы.'],'green',True),'Для проверки: riscv64-linux-gnu-gcc -E demos/06_raw_start.S')
flow('16-task0-plan','Задача 0: план решения','Печать Hello, world! и LF, без стандартной библиотеки C','Задача 0',[('Данные',['.rodata','14 байт','msg / msg_end'],'blue'),('Аргументы',['fd = 1','buf = msg','count = 14'],'yellow'),('write',['ecall','проверить a0','повторить остаток'],'purple'),('Завершить',['exit_group','0 или 1','без ret'],'green')],'Сначала формируем данные и контракт запроса; затем обрабатываем результат.')
def vertical_message(id,title,sub,partial=False):
    s=Slide(id,title,sub,'Задача 0');vals=['48','65','6C','6C','6F','2C','20','77','6F','72','6C','64','21','0A']
    # One continuous vertical byte map; higher addresses at the top.
    x=260;y=196;h=28
    s.txt(x-20,y-9,'msg_end = msg + 14',19,True,True,'end',maxw=240)
    for i in range(13,-1,-1):
        yy=y+(13-i)*h;s.rect(x,yy,190,h,'green' if (partial and i<5) or (not partial and i==13) else 'yellow' if partial else 'blue',0);s.txt(x-12,yy+21,f'msg+{i:02d}',18,False,True,'end');s.txt(x+95,yy+21,vals[i],19,True,True,'middle')
    s.txt(x-12,y+14*h+17,'msg',19,True,True,'end');s.arrow(480,585,480,200)
    if partial:
        s.card(560,212,672,150,'Уже записано 5 байт',['Остаток начинается с msg + 5'],'green');s.card(560,400,672,167,'Следующий запрос',['s0 = msg + 5','s1 = 14 − 5 = 9'],'yellow',True);s.path([(556,478),(500,478),(500,y+8*h+h/2),(454,y+8*h+h/2)])
        s.foot('Повторяем write(1, msg+5, 9), а не исходный write: иначе дублируем байты.')
    else:
        s.rect(560,230,672,285,'dark');s.lines(585,280,['la s0, msg','la s1, msg_end','sub s1, s1, s0','','# s1 = 14'],28,47,mono=True,color='#E7F1FB',maxw=620);s.foot('Метки — адреса; msg_end указывает за последним байтом, поэтому разность равна 14.')
    s.end()
vertical_message('17-task0-labels','Две метки позволяют вычислить длину','Директива .ascii не добавляет NUL')
vertical_message('18-partial-write','Короткая запись: продолжить с остатка','Пример: write запросил 14 байт, вернул 5',True)
flow('19-exit','Как завершить программу','Код завершения и вывод — разные каналы','Задача 0',[('Регистры',['a0 = 0','a7 = 94'],'blue'),('ecall',['exit_group','процесс завершён'],'purple'),('Оболочка',['echo $?','0 = успех'],'green')],'exit_group не возвращается. exit (93) завершает вызывающий поток, exit_group — всю группу.')
# read buffer before after
s=Slide('20-read','read: ядро заполняет буфер','read(0, buf, 8), входные данные: abc','Ввод')
for j,vals in enumerate([['00']*8,['61','62','63','00','00','00','00','00']]):
    x=142+j*440;s.txt(x+100,200,'До read' if j==0 else 'После read',25,True,anchor='middle')
    for i in range(7,-1,-1):
        y=221+(7-i)*44;s.txt(x-12,y+28,f'buf+{i}',19,False,True,'end');s.rect(x,y,200,44,'green' if j and i<3 else 'gray',0);s.txt(x+100,y+29,vals[i],24,True,True,'middle')
    s.arrow(x+226,570,x+226,225)
s.arrow(380,398,474,398);s.txt(427,377,'ecall',21,True,True,'middle');s.card(870,235,362,292,'Аргументы',['a7 = 63','a0 = 0','a1 = &buf','a2 = 8','a0 → 3'],'blue',True);s.foot('read возвращает число реально прочитанных байт; остаток буфера не очищает.');s.end()
s=Slide('21-read-results','Три возможных результата read','При count > 0 и блокирующем дескрипторе','Ввод');s.rect(438,188,404,76,'purple');s.txt(640,234,'ecall → результат a0',27,True,anchor='middle')
for i,(t,l,c) in enumerate([('a0 > 0',['Есть данные','обрабатываем','ровно a0 байт'],'green'),('a0 = 0',['EOF','новых байт нет','завершаем цикл'],'gray'),('a0 < 0',['-errno','-EINTR: повтор','иначе ошибка'],'red')]):
    x=48+i*404;s.card(x,365,376,193,t,l,c);s.path([(640,266),(640,303),(x+188,303),(x+188,358)])
s.foot('Нет данных сейчас ≠ EOF: блокирующий read может ждать, nonblocking — EAGAIN.');s.end()
compare('22-errno','Одна ошибка — два представления','Пример: write(-1, buf, 1) → EBADF','Ввод',('C / libc',['write(...) = -1','errno = EBADF (9)','errno читаем лишь','после ошибки'],'yellow'),('Raw ecall',['a0 = -9','-EBADF','errno не устанавливается','Проверяем сам результат'],'red'),'brk — особый случай, не следует общей схеме отрицательного кода ошибки.')
flow('23-pipe','Откуда берётся EOF?','Перенаправление и pipe передают байты, не команды терминала','Ввод',[('printf',['abc','закрывает pipe'],'blue'),('pipe',['61 62 63','конец после закрытия','всех пишущих fd'],'yellow'),('read',['1, 1, 1','затем 0','EOF'],'green')],'В терминале Ctrl+D на пустой строке может дать EOF; для тестов удобнее файл или pipe.')
s=Slide('24-task1-plan','Задача 1: конвейер из одного байта','Размер входа неизвестен; один буфер используется многократно','Задача 1')
for x,t,ls,c in [(48,'Прочитать',['read(0,&b,1)','a0 = ?'],'blue'),(452,'Преобразовать',['97 ≤ b ≤ 122?','если да: b − 32'],'yellow'),(856,'Записать',['write(1,&b,1)','a0 = 1?'],'green')]:s.card(x,222,376,166,t,ls,c)
s.arrow(429,302,447,302);s.arrow(833,302,851,302);s.path([(1044,390),(1044,460),(236,460),(236,393)]);s.txt(640,451,'успех: следующий байт',24,True,anchor='middle')
s.rect(48,520,376,60,'gray');s.txt(236,558,'EOF → exit_group(0)',21,True,anchor='middle');s.path([(72,389),(72,515)])
s.rect(856,520,376,60,'red');s.txt(1044,558,'ошибка → exit_group(1)',21,True,anchor='middle');s.path([(1207,389),(1207,515)])
s.foot('На EINTR повторяем ту же операцию; прочие ошибки чтения или записи завершают программу.');s.end()
s=Slide('25-ascii','ASCII: меняем только диапазон a…z','Все остальные значения 0…255 остаются без изменений','Задача 1'); s.txt(48,222,'Границы диапазона',24,True);s.cells(48,250,['96','97','98','…','121','122','123'],['gray','yellow','yellow','yellow','yellow','yellow','gray'],w=95);s.cells(48,330,['`','a','b','…','y','z','{'],['gray','yellow','yellow','yellow','yellow','yellow','gray'],w=95);s.txt(48,438,'После преобразования',24,True);s.cells(48,467,['`','A','B','…','Y','Z','{'],['gray','green','green','green','green','green','gray'],w=95);s.card(760,250,472,282,'Правило',['если 97 ≤ b ≤ 122:','    b ← b − 32','иначе:','    b остаётся прежним'],'blue');s.foot('Не используем locale и Unicode-преобразование; задача определена над ASCII-байтами.');s.end()
codeflow('26-lbu','lbu вместо lb: байт как число','Например, в памяти хранится 0xFF','Задача 1',['lbu t0, 0(s0)','# t0 = 255','','lb  t0, 0(s0)','# t0 = -1'],('Почему lbu',['Диапазон 0…255','Удобен для ASCII','bltu / bgtu сравнивают','без знака','sb пишет младшие 8 бит'],'blue'),'Для остальных байтов, включая 0x00 и 0xFF, значение должно сохраниться.')
s=Slide('27-one-byte','Один байт проходит весь цикл','Вход: q! → выход: Q!; показано состояние первой итерации','Задача 1')
s.txt(48,220,'stdin',27,True);s.cells(48,251,['71','21'],['blue','gray'],w=95,h=65,labels=['q','!']);s.txt(48,360,'Следующий байт: !',21)
s.card(375,202,380,128,'После read',['[s0] = 0x71 (q)'],'yellow');s.card(375,431,380,128,'После sb',['[s0] = 0x51 (Q)'],'green');s.arrow(244,283,368,283);s.txt(291,263,'read',20,True,True,'middle');s.arrow(565,337,565,423);s.txt(585,374,'lbu / addi −32 / sb',22,True,maxw=350)
s.arrow(762,495,902,495);s.txt(829,475,'write',21,True,True,'middle');s.txt(915,430,'stdout',27,True);s.cells(915,462,['51'],['green'],w=95,labels=['Q']);s.foot('Сначала записываем Q, потом читаем ! в ту же ячейку; после EOF байт не обрабатываем.');s.end()
codeflow('28-retry','EINTR: повторяем именно прерванную операцию','Если прервана запись, новый read уничтожит ещё не выведенный байт','Задача 1',['write_byte:','  # a0..a2, a7','  ecall','  li t0, -EINTR','  beq a0, t0, write_byte','  # проверить a0 == 1','  j read_next'],('Состояние',['В буфере Q','write → -EINTR','В буфере всё ещё Q','Повторяем write','Только затем read'],'yellow'),'При count=1 положительный успешный результат равен 1; 0 трактуем как отсутствие прогресса.')
# brk graphical
s=Slide('29-brk','brk: граница области данных','Виртуальные адреса растут вверх; B — текущая граница heap','Память')
for j in range(2):
    x=164+j*580;s.txt(x+188,200,'До brk' if j==0 else 'После brk(B + 4096)',25,True,anchor='middle')
    s.rect(x,230,376,82,'gray',0);s.txt(x+188,278,'Свободная область',24,True,anchor='middle')
    s.rect(x,312,376,83,'green' if j else 'gray',0);s.txt(x+188,361,'4096 новых байт' if j else 'Ещё не выделено',24,True,anchor='middle')
    s.rect(x,395,376,83,'blue',0);s.txt(x+188,443,'Существующий heap',24,True,anchor='middle')
    s.rect(x,478,376,83,'purple',0);s.txt(x+188,527,'.data / .bss',25,True,True,'middle')
    s.arrow(x-46,560,x-46,231); yy=312 if j else 395;s.txt(x-8,yy+5,'B+4096' if j else 'B',20,True,True,'end');s.path([(x-2,yy),(x+40,yy)]); 
    if j:s.txt(x-8,400,'B',20,True,True,'end')
s.arrow(570,352,700,352);s.foot('Схема условная, не в масштабе. brk меняет виртуальную границу доступной памяти.');s.end()
flow('30-brk-check','brk: запросить, сравнить, использовать','В отличие от read/write, raw brk возвращает адрес','Память',[('Запрос',['brk(0)','a0 = B'],'blue'),('Увеличить',['brk(B+4096)','a0 = R'],'yellow'),('Проверить',['R == B+4096?','да: использовать','нет: ошибка'],'green')],'Не смешиваем ручной brk с malloc/glibc: они могут конфликтовать за одну область памяти.')
flow('31-inline-why','Зачем inline asm?','Когда нужна отдельная машинная инструкция внутри C','Встроенный asm',[('C-код',['x, y','обычные переменные'],'blue'),('GCC',['Выбор регистров','подстановка %0…'],'yellow'),('Инструкция',['add a?, a?, a?','или ecall'],'purple'),('C-результат',['result','обычная переменная'],'green')],'Не нужно вручную писать пролог функции; компилятор должен знать контракт вставки.')
codeflow('32-inline-basic','Basic asm: текст без операндов','Безопасный минимальный пример и глобальная вставка','Встроенный asm',['asm("nop");','','asm(".pushsection .data\\n"','    "var1: .byte 0\\n"','    ".popsection\\n");'],('Что важно',['Нет списка операндов','Текст передаётся ассемблеру','Глобально — директивы','В функции — инструкция','Не скрывать порчу регистров'],'blue'),'Basic asm не даёт полного контракта для регистров и C-переменных; используем extended asm.')
s=Slide('33-inline-contract','Extended asm: контракт с компилятором','Шаблон и четыре списка (последний — для asm goto)','Встроенный asm');s.rect(48,205,1184,104,'dark');s.txt(70,270,'asm ( TEMPLATE : OUTPUTS : INPUTS : CLOBBERS : LABELS );',29,True,True,color='#FFFFFF',maxw=1140); items=[('OUTPUTS',['Что получим','=r, +r'],'green'),('INPUTS',['Что передаём','r, i'],'blue'),('CLOBBERS',['Что испортим','t0, memory'],'yellow'),('LABELS',['Куда можем','перейти (goto)'],'purple')];
for i,(t,l,c) in enumerate(items):s.card(48+i*301,352,281,184,t,l,c)
s.foot('Операнды описывают данные; clobbers — дополнительные эффекты; labels — переходы.');s.end()
s=Slide('34-inline-add','Операнды: компилятор выбирает регистры','x=19, y=23; результат — 42','Встроенный asm')
s.rect(48,190,1184,94,'dark');s.txt(70,228,'asm("add %0, %1, %2"',28,True,True,color='#FFFFFF');s.txt(70,263,'    : "=r"(result) : "r"(x), "r"(y));',25,False,True,color='#FFFFFF')
for i,(name,reg,value,c) in enumerate([('%1 → x','a0','19','blue'),('%2 → y','a1','23','blue'),('%0 → result','a0','42','green')]):
    x=48+i*404;s.rect(x,340,376,178,c);s.txt(x+188,382,name,25,True,True,'middle');s.txt(x+188,426,reg,29,True,True,'middle');s.txt(x+188,484,value,42,True,True,'middle')
s.txt(438,451,'+',35,True,anchor='middle');s.txt(842,451,'=',35,True,anchor='middle');s.txt(640,566,'Один возможный машинный код: add a0, a0, a1',28,True,True,'middle');s.foot('Выход может совпасть с входом, если инструкция успевает прочитать все входы.');s.end()
s=Slide('35-inline-clobber','Clobber: компилятор должен знать про t0','Увеличиваем байт по указателю p','Встроенный asm')
s.rect(48,190,625,372,'dark');s.lines(72,235,['lbu t0, 0(%0)','add t0, t0, %1','sb  t0, 0(%0)','',': : "r"(p), "r"(delta)','  : "t0", "memory"'],28,49,mono=True,color='#E7F1FB',maxw=570)
s.txt(728,220,'Память по адресу p',27,True);s.cells(730,245,['40'],['blue'],w=150,h=65);s.arrow(885,278,980,278);s.cells(987,245,['40'],['yellow'],w=150,h=65);s.txt(1062,336,'t0 после lbu',21,True,anchor='middle');s.arrow(1062,342,1062,382);s.cells(987,390,['42'],['yellow'],w=150,h=65);s.txt(1062,480,'t0 после add',21,True,anchor='middle');s.arrow(983,422,883,422);s.cells(730,390,['42'],['green'],w=150,h=65);s.txt(805,480,'память после sb',20,True,anchor='middle');s.txt(728,534,'delta = 2, t0 и память изменились',23,True,maxw=500);s.foot('memory описывает доступ к неописанной памяти; это барьер компилятора, не CPU fence.');s.end()
compare('36-volatile','volatile и memory — разные обещания','Вставка ecall имеет наблюдаемый эффект даже без использования результата','Встроенный asm',('asm volatile',['Не удалять как ненужную','Не считать чистым выражением','Не гарантирует абсолютную','позицию относительно всего кода'],'blue'),('"memory"',['Учитывать чтение/запись','неописанной памяти','Не переносить доступы','через барьер компилятора'],'yellow'),'Для raw write нужны и volatile (эффект вывода), и memory (ядро читает буфер).')
s=Slide('37-inline-ecall','Inline write: фиксированные регистры','Системный вызов диктует регистры; "r" само по себе не диктует a7','Встроенный asm')
s.rect(48,190,680,385,'dark');s.lines(70,226,['register long a0 asm("a0") = fd;','register long a1 asm("a1") = ...;','register long a2 asm("a2") = count;','register long a7 asm("a7") = 64;','','asm volatile("ecall"','  : "+r"(a0)','  : "r"(a1), "r"(a2), "r"(a7)','  : "memory");'],24,39,mono=True,color='#E7F1FB',maxw=640)
for i,(r,v,c) in enumerate([('a0','fd → результат','green'),('a1','адрес буфера','blue'),('a2','число байт','blue'),('a7','номер 64','purple')]):
    y=190+i*80;s.rect(790,y,442,68,c,8);s.txt(810,y+43,r,27,True,True);s.txt(905,y+43,v,25,True,maxw=305)
s.rect(790,520,442,55,'yellow',8);s.txt(1011,554,'memory: чтение буфера',23,True,anchor='middle');s.foot('Локальные register-переменные привязаны к регистрам на границе asm, не на весь срок жизни.');s.end()
# Additional introductory sequence: everyday device -> permissions -> controlled transition.
s=Slide('02a-arduino-board','Arduino Uno R3: программа управляет светодиодом','Пример bare metal: встроенный светодиод на цифровом выводе D13','От оборудования к ОС')
# Simplified board outline with functional components, not an electrical wiring diagram.
s.rect(55,195,642,375,'#087B80',24,False);s.txt(82,240,'Arduino Uno R3',31,True,color='#FFFFFF');s.rect(55,300,65,112,'#C6D1DA',5);s.txt(86,358,'USB',19,True,True,'middle');s.rect(147,260,512,38,'dark',6)
for i in range(14):s.rect(159+i*35,268,22,22,'#B6C5CE',2,False)
s.txt(641,253,'D13',20,True,True,'end',color='#FFFFFF');s.rect(192,364,300,112,'dark',9);s.txt(342,405,'ATmega328P',25,True,True,'middle',color='#FFFFFF');s.txt(342,441,'микроконтроллер',21,anchor='middle',color='#FFFFFF');s.rect(554,364,93,76,'#FFE5B5',10);s.txt(601,397,'LED L',22,True,True,'middle');s.txt(601,424,'D13',19,True,True,'middle');s.arrow(498,402,550,402);s.txt(342,516,'Плата содержит всё необходимое',23,True,anchor='middle',color='#FFFFFF');s.txt(342,543,'для запуска скетча Blink',21,anchor='middle',color='#FFFFFF')
s.card(750,205,482,160,'Программа',['Загружаем скетч в плату','Код запускается после старта'],'blue');s.card(750,405,482,152,'Устройство',['Вывод D13 меняет состояние','Встроенный LED загорается'],'green');s.arrow(991,370,991,400);s.foot('Это функциональная схема платы. Для Blink не требуется внешний светодиод или операционная система.');s.end()
s=Slide('02b-arduino-blink','Arduino Blink: от кода к устройству','Библиотечная функция управляет выводом микроконтроллера без ядра ОС','От оборудования к ОС')
s.rect(48,190,650,388,'dark');s.lines(70,226,['void setup() {','  pinMode(LED_BUILTIN, OUTPUT);','}','void loop() {','  digitalWrite(LED_BUILTIN, HIGH);','  delay(1000);','  digitalWrite(LED_BUILTIN, LOW);','  delay(1000);','}'],24,37,mono=True,color='#E7F1FB',maxw=608)
for i,(t,l,c) in enumerate([('Настройка',['D13 становится выходом'],'blue'),('Светодиод включён',['HIGH · одна секунда'],'green'),('Светодиод выключен',['LOW · одна секунда'],'gray')]):
    y=190+i*130;s.card(765,y,467,114,t,l,c)
    if i<2:s.arrow(998,y+116,998,y+127)
s.arrow(702,365,760,365);s.foot('Arduino runtime повторяет loop(). В Linux доступом к устройствам управляет ядро.');s.end()
s=Slide('02c-privilege','Два режима работы процессора','Механизм аппаратного разделения прав приложений и ядра','Защита')
for x,title,c,ls,cap in [(48,'Пользовательский режим','blue',['Вычисления и обычные регистры','Доступная приложению память'],'Код приложений'),(660,'Привилегированный режим','purple',['Обычные вычисления тоже доступны','Управление защитой и ресурсами'],'Код ядра ОС')]:
    s.rect(x,206,572,356,c);s.txt(x+22,250,title,29,True,maxw=528)
    s.rect(x+22,275,528,76,'white',9);s.txt(x+286,322,cap,27,True,anchor='middle')
    s.txt(x+22,395,'Что разрешено CPU',24,True)
    s.lines(x+22,438,ls,24,44,maxw=528)
s.foot('Режим — состояние CPU. Ядро управляет системой, но приложение не может само снять ограничения.');s.end()
s=Slide('02d-permission','Почему программа не может управлять всем','Процессор проверяет права доступа к своим ресурсам','Защита')
# Contrast general-purpose registers with privileged control/status registers.
s.rect(48,185,420,408,'green',18);s.txt(70,224,'Обычные регистры',28,True);s.txt(70,259,'Доступны приложению',23)
s.rect(70,282,376,65,'dark',10);s.txt(258,324,'li t0, 42',29,True,True,'middle',color='#E7F1FB')
s.txt(70,384,'t0',26,True,True);s.txt(126,384,'— временный регистр',23)
s.lines(70,429,['Записываем число 42.','Обычная операция','в пользовательском режиме.'],23,35,maxw=376)
s.rect(70,536,376,40,'#FFFFFF',8,False);s.txt(258,563,'Разрешено',23,True,anchor='middle',color='#176C55')
s.rect(492,185,740,408,'red',18);s.txt(514,224,'Привилегированный регистр',28,True)
s.rect(514,246,696,73,'dark',10)
# Individual operands keep a fixed-width font and point to their explanations.
for x,t,col in [(625,'csrr','#8DD9F8'),(780,'t0,','#FBD38D'),(998,'sstatus','#FCA5A5')]:s.txt(x,291,t,32,True,True,'middle',color=col)
for x in (625,780,998):s.arrow(x,323,x,346)
for x,w,t,ls,c in [(514,218,'csrr',['Прочитать','системный регистр'],'blue'),(742,145,'t0',['Куда','записать'],'yellow'),(897,313,'sstatus',['Регистр состояния','привилегированного режима','Напр., флаги прерываний'],'white')]:
    s.rect(x,351,w,129,c,10);s.txt(x+12,383,t,24,True,True);s.lines(x+12,414,ls,21,26,maxw=w-24)
s.rect(514,496,696,80,'#FFFFFF',10,False);s.txt(862,525,'Доступ запрещён в пользовательском режиме',23,True,anchor='middle',color='#9C342B',maxw=672);s.txt(862,553,'Возникает исключение: недопустимая инструкция',21,anchor='middle',maxw=672)
s.foot('В следующей схеме разберём, как CPU проверяет именно это правило доступа.');s.end()
s=Slide('02e-trap-kinds','Trap: событие, меняющее ход исполнения','CPU передаёт управление заранее настроенному обработчику','Механизм trap')
s.card(48,200,558,186,'Исключение',['Связано с текущей инструкцией','Например: запрещённое чтение CSR'],'red')
s.card(674,200,558,186,'Прерывание',['Не зависит от текущей инструкции','Например: событие таймера'],'yellow')
s.path([(327,390),(327,419),(640,419),(640,452)]);s.path([(953,390),(953,419),(640,419),(640,452)])
s.rect(266,460,748,108,'purple');s.txt(640,499,'Обработчик события в ядре ОС',28,True,anchor='middle');s.txt(640,538,'Ядро определяет дальнейшие действия',23,anchor='middle')
s.foot('Trap — общий механизм. Далее используем его намеренно для запроса услуги у ядра.');s.end()
s=Slide('03a-trap-csr','Что нужно сохранить при trap','Чтобы приложение можно было продолжить после обработки запроса','Механизм системного вызова')
s.rect(48,214,348,354,'blue');s.txt(68,251,'Перед входом',27,True)
s.rect(68,271,308,90,'dark',9);s.txt(84,304,'pc = 0x10000',24,True,True,color='#E7F1FB');s.txt(84,337,'ecall',26,True,True,color='#E7F1FB')
s.lines(68,403,['Регистры приложения','Пользовательский режим'],23,36,maxw=308)
s.card(466,214,362,354,'Сохраняет CPU',['Адрес ecall: 0x10000','Причину события','Предыдущий режим','Задаёт PC обработчика','и привилегированный режим'],'purple')
s.card(898,214,334,354,'Сохраняет ядро',['Обычные регистры','Состояние приложения','Затем выполняет запрос'],'yellow')
s.arrow(402,392,460,392);s.arrow(834,392,892,392)
s.foot('Аппаратура сохраняет сведения о trap; обычные регистры сохраняет код обработчика.');s.end()
s=Slide('03b-sret','sret: возврат из обработчика','Тот же запрос: записано 14 байт, приложение должно продолжить работу','Механизм системного вызова')
s.rect(48,190,554,384,'purple');s.txt(70,231,'Ядро готовит возврат',28,True)
s.rect(70,255,510,62,'white',8);s.txt(90,294,'a0 = 14',27,True,True);s.txt(270,294,'Результат записи',22)
s.rect(70,328,510,62,'white',8);s.txt(90,367,'0x10000 + 4',26,True,True);s.txt(305,367,'Адрес продолжения',20,maxw=255)
s.txt(70,435,'Восстанавливает контекст',24);s.rect(70,462,510,74,'dark',8);s.txt(90,508,'sret',32,True,True,color='#E7F1FB')
s.rect(678,190,554,384,'blue');s.txt(700,231,'Приложение продолжает',28,True)
s.rect(700,255,510,62,'white',8);s.txt(720,294,'pc = 0x10004',27,True,True)
s.rect(700,328,510,62,'green',8);s.txt(720,367,'a0 = 14',27,True,True);s.txt(900,367,'Получен результат',22,maxw=290)
s.rect(700,432,510,104,'white',10);s.txt(955,472,'Режим CPU',22,anchor='middle');s.txt(955,510,'Пользовательский',27,True,anchor='middle')
s.arrow(608,383,672,383)
s.foot('sret восстанавливает адрес продолжения и режим CPU. Обычная ret режим не меняет.');s.end()
s=Slide('06a-crt','CRT: стартовый код программы на C','В трассе puts есть системные вызовы, которых нет в main','Откуда берётся окружение C')
for i,(t,l,c) in enumerate([('Вход в ELF',['_start из CRT','Код запуска'],'blue'),('Подготовка',['Инициализация libc','brk, mprotect…'],'purple'),('Наш main',['puts(…)','write(…)'],'yellow'),('Завершение',['return из main','exit_group(…)'],'green')]):
    x=48+i*301;s.card(x,212,281,232,t,l,c,True)
    if i<3:s.arrow(x+283,328,x+299,328)
s.rect(48,476,1184,103,'white',10);s.txt(70,513,'CRT = C runtime',25,True,True);s.txt(70,551,'Стартовые объекты + код libc организуют вызов main и завершение.',24,maxw=1140)
s.foot('В варианте без стандартного окружения напишем собственный _start и вызов завершения.');s.end()
s=Slide('08a-strace','strace: читаем одну строку трассировки','Наблюдаем вызовы, аргументы и результат, а не каждую инструкцию CPU','Инструменты')
s.rect(48,206,1184,95,'dark');
for i,t in enumerate(['write(','1,','0x10580,','14)','= 14']):s.txt(160+i*240,263,t,33,True,True,'middle',color='#E7F1FB')
for i,(title,l,c) in enumerate([('write',['Имя вызова'],'purple'),('1',['fd: stdout'],'blue'),('0x10580',['Адрес буфера'],'blue'),('14',['Запрошено байт'],'yellow'),('= 14',['Записано байт'],'green')]):
    x=48+i*240;s.rect(x,365,224,145,c);s.txt(x+112,409,title,26,True,True,'middle');s.txt(x+112,457,l[0],20,True,anchor='middle',maxw=208)
for i in range(5):s.arrow(160+i*240,304,160+i*240,361)
s.foot('Отрицательный результат — ошибка; QEMU может показывать -1 errno=N. Адрес в примере условный.');s.end()
s=Slide('08b-strace-host','Как трассировать программу под QEMU','Различаем системные вызовы RISC-V ELF и самого эмулятора','Инструменты')
s.card(48,208,565,350,'Гостевая трасса',['qemu-riscv64 -strace ELF','Вызовы программы RISC-V','write, brk, exit_group','stdout — вывод программы','stderr — трасса'],'green',True);s.card(667,208,565,350,'Хостовая трасса',['strace qemu-riscv64 ELF','Вызовы процесса QEMU','Загрузка, mmap, потоки…','Это другой уровень','Не используем для guest ABI'],'gray',True);s.foot('В занятии используем -strace. Сохранить отдельно: qemu-riscv64 -strace ELF > out.txt 2> trace.txt');s.end()
s=Slide('09a-lf','LF и NUL — разные байты','Перевод строки виден в выводе, терминатор C — часть представления строки','Вывод')
for j,(label,rows,c) in enumerate([('В памяти C',[('buf+3','00','NUL'),('buf+2','0A','LF'),('buf+1','69','i'),('buf+0','48','H')],'blue'),('В stdout',[(' +2','0A','LF'),(' +1','69','i'),(' +0','48','H')],'green')]):
    x=150+j*620;s.txt(x+150,209,label,27,True,anchor='middle')
    for i,(addr,v,ch) in enumerate(rows):
        y=237+i*76;s.rect(x,y,300,66,'gray' if ch=='NUL' else 'yellow' if ch=='LF' else c,0);s.txt(x-12,y+41,addr,19,False,True,'end');s.txt(x+70,y+41,v,28,True,True,'middle');s.txt(x+225,y+41,ch,24,True,True,'middle')
s.arrow(470,376,739,376);s.txt(604,353,'write(..., 3)',23,True,True,'middle');s.foot('LF = Line Feed = 0x0A = \\n. NUL = 0x00 = \\0. write не добавляет и не убирает байты.');s.end()
# The introductory protection sequence: separate the memory layout from CPU state.
s=Slide('02d1-memory-layout','Где находятся программы и ядро','Два процесса — два виртуальных адресных пространства; ядро ОС одно','Защита')
for x,name in [(102,'Процесс A'),(490,'Процесс B')]:
    w=300; s.txt(x+w/2,195,name,28,True,anchor='middle')
    for y,h,lab,c,mono in [(212,80,'Код и данные ядра','purple',False),(292,35,'Недоступно приложению','red',False),(337,53,'Стек','yellow',False),(390,44,'Свободные адреса','gray',False),(434,48,'Heap','green',False),(482,48,'.data / .bss','blue',True),(530,55,'.text / .rodata','blue',True)]:
        s.rect(x,y,w,h,c,0);s.txt(x+w/2,y+h/2+7,lab,22,True,mono,'middle',maxw=w-20)
s.arrow(65,584,65,215)
s.txt(49,205,'Выше',19,True);s.txt(49,604,'Ниже',19,True)
s.card(850,212,382,173,'Ядро ОС',['Одно ядро для процессов.','Защищённое отображение','не означает копию ядра.'],'purple')
s.card(850,405,382,180,'Приложения',['У каждого — свои данные.','Чужая память и память ядра','недоступны напрямую.'],'blue')
s.foot('Условная виртуальная карта, не физическая RAM. Адреса растут вверх; детали отображения — позже.');s.end()

s=Slide('02d1a-cpu-mode','Один процессор — два режима','Два состояния одного CPU, а не два разных процессора','Защита')
# At this point no unexplained trap/ecall/sret labels. The same ordinary instruction illustrates
# that privilege is a CPU state, not an instruction's address or the instruction itself.
for x,heading,pc,mode,c in [(48,'Момент A: код приложения','0x00010000','Пользовательский','blue'),(660,'Момент B: код ядра','0xffffffc000001000','Привилегированный','purple')]:
    w=572;s.rect(x,196,w,159,c);s.txt(x+20,232,heading,27,True,maxw=w-40)
    s.rect(x+20,252,w-40,80,'dark',9);s.txt(x+38,282,pc,23,True,True,color='#E7F1FB');s.txt(x+38,313,'addi t1, t1, 1',26,True,True,color='#E7F1FB')
    s.arrow(x+w/2,360,x+w/2,385)
    s.rect(x,392,w,184,'white',14);s.txt(x+20,428,'Состояние того же CPU',25,True)
    s.txt(x+20,464,'PC: '+pc,22,True,True,maxw=w-40)
    s.rect(x+20,480,w-40,76,c,8);s.txt(x+w/2,509,'Текущий режим',20,anchor='middle');s.txt(x+w/2,540,mode,28,True,anchor='middle')
s.foot('Одна и та же обычная инструкция допустима в обоих режимах. Как меняется режим — разберём далее.');s.end()
s=Slide('02d2-instruction-check','Как CPU проверяет инструкцию','Пример: одна и та же инструкция разрешена ядру, но запрещена приложению','Защита')
# Two inputs merge into a single hardware check.
s.rect(48,188,340,112,'blue');s.txt(68,221,'Текущий режим CPU',25,True,maxw=300);s.txt(68,261,'Из состояния процессора',21,maxw=300)
s.rect(48,339,340,121,'yellow');s.txt(68,372,'Декодированная операция',25,True,maxw=300);s.txt(68,407,'csrr t0, sstatus',25,True,True,maxw=300);s.txt(68,439,'Чтение регистра состояния',19,maxw=300)
s.rect(452,225,370,224,'purple');s.txt(637,265,'Аппаратная проверка',26,True,anchor='middle',maxw=334);s.lines(476,306,['Определить требуемый доступ','Сопоставить с режимом CPU','Проверить разрешение'],23,37,maxw=322);s.txt(637,426,'Доступ разрешён?',24,True,anchor='middle')
s.path([(388,244),(418,244),(418,286),(447,286)]);s.path([(388,399),(418,399),(418,384),(447,384)])
s.rect(886,188,346,126,'green');s.txt(906,222,'Да: привилегированный',25,True,maxw=306);s.lines(906,257,['Чтение sstatus в t0','PC → следующая инструкция'],21,32,maxw=306)
s.rect(886,349,346,133,'red');s.txt(906,383,'Нет: пользовательский',25,True,maxw=306);s.lines(906,420,['Чтение не выполняется','Исключение: illegal instruction'],21,32,maxw=306)
s.path([(822,284),(854,284),(854,251),(881,251)]);s.path([(822,395),(854,395),(854,415),(881,415)])
# Compact worked examples, separate from the flowchart.
s.rect(48,506,1184,82,'white',10);s.txt(70,535,'Примеры в пользовательском режиме:',22,True);s.txt(70,567,'li t0, 42',23,True,True);s.txt(235,567,'разрешено',22,True,color='#176C55');s.txt(490,567,'csrr t0, sstatus',23,True,True);s.txt(755,567,'запрещено',22,True,color='#9C342B');s.txt(1000,567,'Ядру — разрешено',20,True,maxw=212)
s.foot('CPU проверяет режим и операцию, а не имя программы. Недопустимый доступ к CSR вызывает исключение.');s.end()

# The entire round trip follows the separate entry/context/return slides.
s=Slide('03c-syscall-cycle','Один системный вызов целиком','Один CPU последовательно исполняет код приложения, ядра и снова приложения','Механизм системного вызова')
for i,(title,pc,action,mode,c) in enumerate([
 ('До запроса','0x00010000','ecall','Пользовательский','blue'),
 ('Вход в ядро','0xffffffc000001000','Обработка write','Привилегированный','purple'),
 ('После возврата','0x00010004','addi t1, t1, 1','Пользовательский','blue')]):
    x=48+i*404;w=376
    s.rect(x,233,w,337,c);s.txt(x+20,271,title,27,True,maxw=w-40)
    s.rect(x+20,292,w-40,93,'dark',9);s.txt(x+36,323,pc,21,True,True,color='#E7F1FB',maxw=w-72)
    s.txt(x+36,360,action,23,True,i!=1,color='#E7F1FB' if i!=1 else '#FFFFFF',maxw=w-72)
    s.rect(x+20,402,w-40,81,'white',9);s.txt(x+w/2,431,'Режим CPU',20,anchor='middle');s.txt(x+w/2,461,mode,24,True,anchor='middle',maxw=w-52)
    s.txt(x+20,531,['Запрос: записать 14 байт','Ядро обслуживает запрос','a0 = 14'][i],22,True,i==2,maxw=w-40)
s.txt(438,199,'trap',21,True,True,'middle');s.txt(842,199,'sret',21,True,True,'middle')
s.arrow(424,218,450,218);s.arrow(828,218,854,218)
s.foot('Адреса условные. При входе и возврате меняются PC и режим, но процессор остаётся тем же.');s.end()

# Kernel definition: software between application requests and shared resources.
s=Slide('02b1-kernel','Что такое ядро операционной системы','Ядро — программа, которая управляет общими ресурсами компьютера','От оборудования к ОС')
for x,lab in [(48,'Приложение A'),(660,'Приложение B')]:
    s.rect(x,182,572,58,'blue',10);s.txt(x+286,219,lab,26,True,anchor='middle')
    s.arrow(x+286,243,x+286,273)
s.rect(48,278,1184,213,'purple',14)
s.txt(70,314,'Ядро ОС (kernel)',29,True)
for i,(title,lines) in enumerate([('Управляет памятью',['Выделяет память','Разделяет приложения']),('Планирует выполнение',['Распределяет время CPU','Переключает задачи']),('Управляет вводом-выводом',['Работает с драйверами','Обслуживает файлы и устройства'])]):
    x=68+i*385;s.card(x,332,374,143,title,lines,'white')
for i,lab in enumerate(['Оперативная память','Процессор','Диски, экран, сеть']):
    x=68+i*385;s.arrow(x+187,494,x+187,522);s.rect(x,527,374,61,'gray',8);s.txt(x+187,565,lab,24,True,anchor='middle',maxw=350)
s.foot('Ядро — тоже программа: его код и данные находятся в памяти и требуют защиты.');s.end()

# Two complementary parts, not two independent mechanisms of memory protection.
s=Slide('02d1b-protection','Защита: правила ядра и проверка CPU','ОС задаёт политику доступа, аппаратура не позволяет её обойти','Защита')
s.rect(48,184,554,397,'purple');s.txt(70,226,'Программная часть · ядро',28,True,maxw=510)
s.txt(70,263,'Пример правил для приложения A',24)
# A list of policies, not a map of virtual addresses.
for y,h,label,c in [(293,72,'Память ядра','red'),(365,72,'Память другого процесса','gray'),(437,81,'Память приложения A','green')]:
    s.rect(70,y+4,300,h-8,c,8);s.txt(220,y+h/2+7,label,22,True,anchor='middle',maxw=280)
s.txt(385,326,'Нет доступа',20,True,color='#9C342B',maxw=195)
s.txt(385,398,'Не отображена',20,True,maxw=195)
s.txt(385,469,'Доступна',20,True,color='#176C55',maxw=195)
s.txt(385,495,'по правилам',19,maxw=195)
s.txt(70,553,'Ядро настраивает правила изоляции.',23,True,maxw=510)
s.arrow(608,383,672,383)
s.rect(678,184,554,397,'blue');s.txt(700,226,'Аппаратная часть · процессор',28,True,maxw=510)
s.txt(700,263,'CPU проверяет доступ при исполнении.',23,maxw=510)
s.card(700,292,510,114,'Обращение к памяти',['Проверка адреса и прав'],'white')
s.card(700,422,510,114,'Специальная операция',['Проверка текущего режима CPU'],'white')
s.foot('Права на память тоже проверяет аппаратура. Режим CPU защищает в том числе настройки самой защиты.');s.end()

# One actual 32-bit instruction, not the assembly source, is decoded.
s=Slide('02d3-decode','Fetch → Decode → Execute','Как процессор узнаёт, что инструкция обращается к системному регистру','От инструкции к аппаратной проверке')
for i,(title,c) in enumerate([('Fetch · выборка','blue'),('Decode · декодирование','yellow'),('Execute · выполнение','green')]):
    x=48+i*404;s.rect(x,190,376,392,c);s.txt(x+18,230,title,26,True,maxw=340)
# bytes in memory, increasing addresses upwards; instruction word is reconstructed.
s.txt(68,271,'PC = 0x10000',24,True,True)
for i,(addr,b) in enumerate([('0x10003','10'),('0x10002','00'),('0x10001','22'),('0x10000','F3')]):
    y=293+i*43;s.txt(72,y+29,addr,20,False,True);s.rect(217,y,152,43,'white',0);s.txt(293,y+29,b,25,True,True,'middle')
s.txt(68,501,'Слово инструкции:',21,True);s.txt(68,544,'0x100022F3',29,True,True)
# decoder output fields
s.rect(472,264,336,60,'dark',8);s.txt(488,303,'csrr t0, sstatus',25,True,True,color='#E7F1FB',maxw=304)
s.txt(472,354,'Декодер распознаёт:',22,True)
for i,(name,val) in enumerate([('Операция','чтение CSR'),('Источник','sstatus'),('Результат','t0')]):
    y=370+i*61;s.rect(472,y,336,51,'white',7);s.txt(485,y+32,name,20,True,maxw=145);s.txt(792,y+32,val,21,True,i!=0,'end',maxw=158)
# execute decision deferred to next slide
s.txt(876,275,'Перед выполнением',24,True,maxw=336)
s.rect(876,298,336,86,'white',8);s.txt(892,331,'Нужен доступ к CSR.',23,True,maxw=304);s.txt(892,363,'Разрешён ли он?',22,maxw=304)
s.rect(876,410,336,58,'green',8);s.txt(1044,447,'Да: выполнить чтение',22,True,anchor='middle',maxw=304)
s.rect(876,484,336,58,'red',8);s.txt(1044,521,'Нет: исключение',22,True,anchor='middle',maxw=304)
s.arrow(426,386,448,386);s.arrow(830,386,852,386)
s.foot('Декодер распознаёт операцию и операнды. Далее CPU сопоставляет требуемый доступ с текущим режимом.');s.end()

print(f'Generated {len(list(OUT.glob("*.svg")))} SVGs')
