import random
import time
import threading
from io import StringIO
from os import getenv
from pathlib import Path
from tempfile import TemporaryDirectory
from matplotlib import get_data_path
from resvg_py import svg_to_bytes
from rich.console import Console, Group
from rich.live import Live
from rich.table import Column, Table
from rich.progress import Progress, MofNCompleteColumn, TextColumn ,BarColumn,TaskProgressColumn,ProgressColumn
from rich.text import Text
from copy import copy
import itertools
lock = threading.Lock()
callbacks = {}
def on(thing,sync="thread"):
    def fancything(function):
        global callbacks
        callbacks.setdefault(thing, []).append({"func":function,"sync":sync})
        return function
    return fancything

def callback(name,*stuff,**morestuff):
    global callbacks
    for callback in callbacks.get(name,[]):
        if callback["sync"] == "thread":
            threading.Thread(target=callback["func"],daemon=True,args=(*stuff,),kwargs=morestuff).start()
class LastSeenColumn(ProgressColumn):
    def render(self, task):
        seconds = max(0, int(time.time()) - task.fields["lastseen"])
        now = time.time()
        cutoff = min(60,task.fields["demos"] and now-task.fields["demos"][0] or 60)
        # persecond = f"{len(list(itertools.dropwhile(lambda x: x < now - cutoff,task.fields["demos"])))/cutoff:.2f}"
        return Text.from_markup(f"{"[red]" if seconds > 60 else "[white]"}{len(list(itertools.dropwhile(lambda x: x < now - cutoff,task.fields["demos"])))/cutoff:.2f} demos/s {task.fields["whoparsed"]:>10,} total parsed")
class TaskBarColumn(BarColumn):
    def render(self, task):
        bar = super().render(task)
        if "complete_style" in task.fields:
            bar.complete_style = bar.finished_style = task.fields["complete_style"]
        return bar


class Statsstuff(ProgressColumn):
    def render(self, task):
        # seconds = max(0, int(time.time()) - task.fields["savedata"]["demos"])
        now = time.time()
        if not task.fields["savedata"]:
            return Text("waiting for data")
        cutoff = min(90,task.fields["savedata"]["demos"] and now-task.fields["savedata"]["demos"][0] or 60)
        persecond = f"{len(list(itertools.dropwhile(lambda x: x < now - cutoff,task.fields["savedata"]["demos"])))/cutoff:>3.2f}"
        behind = " ".join([str(int(task.fields["savedata"]["timestamp"])//3600).rjust(4),"h", str(int(((task.fields["savedata"]["timestamp"]) % 3600) // 60)).rjust(2),"m", str(int((task.fields["savedata"]["timestamp"]) % 60)).rjust(2),"s"])
        savequeue = task.fields["savedata"]["savequeue"]
        # return Text(f"Saves/S: [gold]{persecond}[white] behind: [gold]{behind}[white] Savequeue: [gold]{savequeue:>3}[white] Mostrecentmatchid: [gold]{task.fields["savedata"]["lastmatchid"]:>3}[white]")
        # return Text("woag")
        return Text.from_markup(
        f"Saves/S:[gold1]{persecond}[/] "
        f"behind:[gold1]{behind}[/] "
        f"Savequeue:[gold1]{savequeue:>3}[/] "
        f"Mostrecentmatchid:[gold1]{task.fields["savedata"]["lastmatchid"]:>3}[/]",
        style="white",
)
class OrderedProgress(Progress):
    def get_renderables(self):
        yield self.ranked_table()

    def ranked_table(self, *, public=False, numbered=False):
        rows = [copy(task) for task in self.tasks]
        total = sum(row.completed for row in rows)

        for row in rows:
            row.total = total

            row.description = f"[white]{row.description}"

        rows.sort(key=lambda row: row.completed, reverse=True)
        return self.make_tasks_table(rows)


def render_status_svg(workers: Table):
    console = Console(file=StringIO(), record=True, width=max(100, progress.console.width))
    console.print(Group(progress, workers, savestats))
    return console.export_svg(title="Demo updater (updates every like 2s)")


def write_status_svg(path: Path):
    """Publish complete live and link-preview frames using atomic renames."""
    with lock:
        workers = downloaderprogress.ranked_table(public=True)
        preview_workers = downloaderprogress.ranked_table(numbered=True)
    with TemporaryDirectory(dir=path.parent) as directory:
        temporary = Path(directory) / "status.svg"
        temporary.write_text(render_status_svg(workers), encoding="utf-8")
        temporary.replace(path)
        fonts = Path(get_data_path()) / "fonts" / "ttf"
        png = svg_to_bytes(
            svg_string=render_status_svg(preview_workers).replace("font-family: arial;", "font-family: DejaVu Sans;"),
            width=1200,
            skip_system_fonts=True,
            font_family="DejaVu Sans",
            monospace_family="DejaVu Sans Mono",
            font_files=[str(fonts / name) for name in (
                "DejaVuSansMono.ttf", "DejaVuSansMono-Bold.ttf", "DejaVuSans-Bold.ttf"
            )],
        )
        preview = Path(directory) / "preview.png"
        preview.write_bytes(png)
        preview.replace(path.with_name("preview.png"))


class StatusDisplay(Live):
    def __init__(self, *, every_n_frames: int, path: str | Path = "status.svg"):
        if type(every_n_frames) is not int or every_n_frames < 1:
            raise ValueError("every_n_frames must be a positive integer")
        super().__init__(Group(progress, downloaderprogress, savestats),  console=Console(force_terminal=False),
    refresh_per_second=10,
    transient=True,
    redirect_stdout=False,
    redirect_stderr=False)
        self.every_n_frames = every_n_frames
        self.path = Path(path)
        self.frame = 0

    def refresh(self):
        super().refresh()
        self.frame += 1
        if self.frame % self.every_n_frames == 0:
            try:
                write_status_svg(self.path)
            except (OSError, ValueError) as error:
                self.console.log(f"Could not write status snapshot: {error}", markup=False)

tabledata = {"completed": 0, "democorrect": 0, "demoretry": 0, "demobad": 0, "valveproblem":0}
progress = Progress(
    TextColumn("[progress.description]{task.description}"),
    TaskBarColumn(pulse_style="yellow", complete_style="cyan", finished_style="green"),
    MofNCompleteColumn("/", table_column=Column(justify="right")),
    TaskProgressColumn(justify="right"),
    TextColumn("{task.fields[moreinfo]}"),
)
savestats = Progress(    TextColumn("[progress.description]{task.description}"),Statsstuff())
tasks = {}
downloadertasks = {}
tasks["main"] = progress.add_task(
    "[red]batch progress", total=1000, start=False, complete_style="cyan",moreinfo =""
)
tasks["salted"] = progress.add_task("[red]demo urls", total=1000, start=False, complete_style="magenta",moreinfo="")
downloaderprogress = OrderedProgress(    TextColumn("[progress.description]{task.description}"),
    TaskBarColumn(pulse_style="yellow", complete_style="cyan", finished_style="green"),
    MofNCompleteColumn("/", table_column=Column(justify="right")),
    TaskProgressColumn(justify="right"), LastSeenColumn())
statsbar = savestats.add_task("[pink]stats",savedata = {})
status_display = StatusDisplay(every_n_frames=2, path=getenv("STATUS_SVG_PATH", "status.svg"))
status_display.start(refresh=True)
@on("loadinggames")
def loadinggames():
    # with lock:
        progress.reset(tasks["main"], start=False, visible=True,description= "[pink]pulling matchids",total=1)
        progress.reset(tasks["salted"], start=False, visible=True,total=1,moreinfo = f"[blue]{tabledata["democorrect"]} [yellow]{tabledata["demoretry"]} [red]{tabledata["demobad"]} [gray]{tabledata["valveproblem"]}")
@on("loadinggamesdone")
def loadinggames(queuesize,newtasks):
    # with lock:
        progress.start_task(tasks["main"])
        progress.start_task(tasks["salted"])
        progress.update(tasks["main"],total=queuesize,description = newtasks and "[green]new demos" or "[red]broken demos")
        progress.update(tasks["salted"],total=queuesize)
        tabledata["total"] = queuesize
@on("gamerequested")
def gamerequested(index, demourl):
    # with lock:
        progress.update(tasks["main"], completed=index, )
@on("broken")
def broken():
    with lock:
        tabledata["valveproblem"] +=1 
        progress.update(tasks["salted"], advance=  0,moreinfo = f"[blue]{tabledata["democorrect"]} [yellow]{tabledata["demoretry"]} [red]{tabledata["demobad"]} [gray]{tabledata["valveproblem"]}" )

parser_totals = {}
@on("whoparsed")
def set_parser_totals(totals):
    with lock:
        parser_totals.update(totals)

@on("salted")
def salted(sucses):
    with lock:
        tabledata["democorrect"] += int(sucses is True)
        tabledata["demoretry"] += int(sucses is None)
        tabledata["demobad"] += int(sucses is False)
        progress.update(tasks["salted"], advance=  1,moreinfo = f"[blue]{tabledata["democorrect"]} [yellow]{tabledata["demoretry"]} [red]{tabledata["demobad"]} [gray]{tabledata["valveproblem"]}" )
@on("savedgame")
def savedgame(match_id,timetosave,savequeue,whoparsed):
    with lock:
        parser_totals[whoparsed] = parser_totals.get(whoparsed, 0) + 1
        if whoparsed in downloadertasks:
            downloaderprogress.update(downloadertasks[whoparsed], whoparsed=parser_totals[whoparsed])
        tabledata.setdefault("savestatus",{"demos":[]})
        now = int(time.time())
        tabledata["savestatus"]["demos"] = list(itertools.dropwhile(lambda x: x < now - 120,[*tabledata["savestatus"]["demos"],now]))
        tabledata["savestatus"]["lastmatchid"] = match_id
        tabledata["savestatus"]["timestamp"] = timetosave
        tabledata["savestatus"]["savequeue"] = savequeue
        savestats.update(statsbar,savedata = tabledata["savestatus"])
@on("heardfrom")
def heardfrom(token):
    with lock:
        tabledata.setdefault(token,{"demos":[]})
        if token not in downloadertasks:
            downloadertasks[token] = downloaderprogress.add_task(
                f"[white]{token}", total=None, complete_style="cyan",lastseen=int(time.time()),demos=[],whoparsed=parser_totals.get(token,0)
            )
        downloaderprogress.update(downloadertasks[token],lastseen= int(time.time()))
@on("submitdemo")
def submitdemo(token,democount,savequeue):
    with lock:
        tabledata.setdefault(token,{"demos":[]})
        now = int(time.time())
        tabledata[token]["demos"] = list(itertools.dropwhile(lambda x: x < now - 120,[*tabledata[token]["demos"],*[now]*democount]))
        tabledata["completed"] += democount
        if token not in downloadertasks:
            downloadertasks[token] = downloaderprogress.add_task(
                f"[white]{token}", total=None,lastseen=int(time.time()), complete_style="cyan",demos=[],whoparsed=parser_totals.get(token,0)
            )
        downloaderprogress.update(downloadertasks[token],  advance=democount,demos=tabledata[token]["demos"])

@on("geturl")
def geturl(token,count):
    pass


def generate_table() -> Table:
    """Make a new table."""
    table = Table()
    table.add_column("ID")
    table.add_column("Value")
    table.add_column("Status")

    for row in range(random.randint(2, 6)):
        value = random.random() * 100
        table.add_row(
            f"{row}", f"{value:3.2f}", "[red]ERROR" if value < 50 else "[green]SUCCESS"
        )
    return table


# with Live(generate_table(), refresh_per_second=4) as live:
#     for _ in range(40):
#         time.sleep(0.04)
#         live.update(generate_table())


# docker compose up -d update && docker compose attach update; docker compose kill update
