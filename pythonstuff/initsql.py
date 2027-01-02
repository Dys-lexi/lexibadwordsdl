from contextvars import ContextVar
from psycopg2 import pool
from psycopg2.extras import execute_values
from cachetools import cached, LRUCache, TTLCache
import os
import re
import inspect
import random
import threading
from datetime import datetime
from uuid import uuid4
from weakref import WeakSet
import time
try:
    pgpool = pool.ThreadedConnectionPool(5, 300, dsn="postgresql://pguserm:hiddenpassword@postgres:3452/realdb")
except:
    pgpool = pool.ThreadedConnectionPool(5, 300, dsn="postgresql://pguserm:hiddenpassword@localhost:3449/realdb")
chatfilterroot = "./chatfilters/"

def threadedprint(*args):
  
    threading.Thread(target=threadedprintreal, args = args, kwargs = {"line": str(inspect.currentframe().f_back.f_lineno),"func": str(inspect.currentframe().f_back.f_code.co_name)}, daemon=True).start()

def threadedprintreal(*args,**kwargs):
    output = []
    for arg in args:
        if isinstance(arg, list) or  isinstance(arg, tuple):
            # print(arg["func"](*arg.get("args",[])))
            # print("meow",arg[0](*arg[1:]))
            output.append(str(arg[0](*arg[1:])))
        else:
            output.append(str(arg))
    print(" ".join(output),function=kwargs["func"],line=kwargs["line"])
class returningthread(threading.Thread):
    
    def __init__(self, group=None, target=None, name=None,
                 args=(), kwargs={}, Verbose=None):
        threading.Thread.__init__(self, group, target, name, args, kwargs)
        self._return = None

    def run(self):
        if self._target is not None:
            self._return = self._target(*self._args,
                                                **self._kwargs)
    def join(self, *args):
        threading.Thread.join(self, *args)
        return self._return

realprint = print
linecolours = {}
lastfuncline = ""
def print(*message, end="\033[0m\n",function = None,line=None):
    global linecolours, lastfuncline
    message = (
        " ".join([str(i) for i in message])
        .replace("[110m", "[38;2;200;200;200m")
        .replace("[111m", "[38;2;80;229;255m")
        .replace("[112m", "[38;2;213;80;16m")
    )


    function = function or  str(inspect.currentframe().f_back.f_code.co_name)
    line = line or str(inspect.currentframe().f_back.f_lineno)
    if line not in linecolours:
        while True:
            colour = random.randint(0, 255)
            if colour not in DISALLOWED_COLOURS:
                break
        linecolours[line] = colour
    currentfuncline = f"{line},{function}"
    if False:
        realprint(
            f"[0m{(('[' + function[:9].ljust(9) + ']') if currentfuncline != lastfuncline else '⯈'.ljust(11))}{('[' + line.ljust(3) + ']')}[{datetime.now().strftime('%H:%M:%S %d/%m')}] {message}"
        )
    else:
        realprint(
            f"[38;2;126;89;140m{('[' + line.rjust(3) + ']')}[38;2;27;64;152m[{datetime.now().strftime('%H:%M:%S %d/%m')}][38;5;{linecolours[line]}m {(message)}",
            end=end,
        )
                    # f"[38;2;215;22;105m{(('[' + function[:9].ljust(9) + ']') if currentfuncline != lastfuncline else '⯈'.ljust(11))}[38;2;126;89;140m{('[' + line.ljust(3) + ']')}[38;2;27;64;152m[{datetime.now().strftime('%H:%M:%S %d/%m')}][38;5;{linecolours[line]}m {(message)}",

    lastfuncline = currentfuncline


DISALLOWED_COLOURS = (
    0,
    52,
    16,
    18,
    17,
    20,
    23,
    25,
    24,
    59,
    60,
    62,
    61,
    58,
    65,
    95,
    61,
    54,
    92,
    102,
    101,
    232,
    233,
    234,
    235,
    236,
    237,
    238,
    239,
    240,
    57,
    56,
    19,
    91,
    89,
    90,
    88,
    96,
    53
)


@cached(cache=TTLCache(maxsize=10, ttl=600))
def getbadwords():
    files = os.listdir(chatfilterroot)
    wordslist = []
    for file in files:
        with open(f"{chatfilterroot}{file}","r") as fing:
            for line in fing.readlines():
                stripped = line.strip()
                if stripped and not stripped.startswith("###") and len(stripped):
                    wordslist.append(stripped)
    return r'\b(' + '|'.join([re.escape(w) for w in [word.replace('\x00', '') for word in wordslist if word.replace('\x00', '') not in  ['%', '_', '']]]) + r')\b'
def getpriority(ditionary, *priority, **kwargs):
    """Gets dictionary value using priority-based key lookup with fallbacks"""
    for route in priority:
        if not route:
            continue
        output = ditionary.copy()
        if isinstance(route, str):
            route = [route]
        for place in route:
            output = output.get(place, {})
        if output != {}:
            return output
    return kwargs.get("nofind", None)


class querywrapper:
    def __init__(self):
        self.pool = pgpool
        self.conn = pgpool.getconn()
        self.c = self.conn.cursor()
        self._streams = WeakSet()

    def __enter__(self):
        return self

    def execute(self, *query):
        self.c.execute(*query)

    def stream(self, sql, params=None, *, batch_size=1):
        """Iterate over SELECT results within this wrapper's transaction."""
        if self.c.closed:
            raise RuntimeError("querywrapper is closed")
        if not isinstance(batch_size, int) or batch_size < 1:
            raise ValueError("batch_size must be a positive integer")
        rows = self._stream_rows(sql, params, batch_size)
        self._streams.add(rows)
        return rows

    def _stream_rows(self, sql, params, batch_size):
        with self.conn.cursor(name=f"stream_{uuid4().hex}") as cursor:
            cursor.itersize = batch_size
            cursor.execute(sql, params)
            yield from cursor

    def _close_streams(self):
        for rows in list(self._streams):
            rows.close()
        self._streams.clear()

    def fetchall(self):
        return self.c.fetchall()

    def execute_values(self, sql, rows, page_size=500):
        return execute_values(self.c, sql, rows, page_size=page_size)

    def fetchone(self):
        return self.c.fetchone()

    def commit(self):
        self._close_streams()
        self.conn.commit()

    def rollback(self):
        self._close_streams()
        self.conn.rollback()

    def __exit__(self, exc_type, exc_val, exc_tb):
        try:
            if exc_type:
                self.rollback()
        finally:
            self.cleanup()
        return False  # important: don't suppress exceptions

    def cleanup(self):
        try:
            self._close_streams()
            self.c.close()
        except Exception as e:
            print("error when closing conn", e)
        finally:
            self.pool.putconn(self.conn)


with querywrapper() as query:
    query.execute("""SELECT tablename   FROM pg_tables""")
    tables = list(map(lambda x: x[0] ,query.fetchall()))
def init():
    print("init")
    conn = pgpool.getconn()

    c = conn.cursor()
    # c.execute("DROP TABLE IF EXISTS match")
    # c.execute("DROP TABLE IF EXISTS chat")
    # c.execute("DROP TABLE IF EXISTS events")
    # c.execute("DROP TABLE IF EXISTS players")
    c.execute("""CREATE TABLE IF NOT EXISTS match (
    match_id INTEGER,
    game_mode TEXT,
    game_mode_id INTEGER,
    game_build INTEGER,
    duration_s INTEGER,
    match_mode TEXT,
    match_mode_id INTEGER,
    outcome TEXT,
    outcome_id INTEGER,
    players JSONB,
    account_ids INTEGER[],
    teams JSONB,
    unix INTEGER,
    winning_team INTEGER,
    parsedcorrectly BOOLEAN,
    retrycount INTEGER,
    PRIMARY KEY (match_id)
    )""")

    c.execute("""CREATE TABLE IF NOT EXISTS events (
    assists JSONB,
    killer_account_id INTEGER,
    killer_class_id INTEGER,
    killer_entity_class TEXT,
    killer_ability_id BIGINT,
    game_time INTEGER,
    victim_dropped_souls INTEGER,
    first_blood BOOLEAN,
    match_id INTEGER,
    type TEXT,
    victim_account_id INTEGER,
    tick INTEGER,

    victim_class_id INTEGER,
    victim_entity_class TEXT,
    event_number INTEGER,
    PRIMARY KEY(match_id, event_number)
    )""")
        # victim_class TEXT,
            # killer_class TEXT,
    c.execute("""CREATE TABLE IF NOT EXISTS chat (
    game_time INTEGER,
    all_chat BOOLEAN,
    account_id INTEGER,
    kills INTEGER,
    deaths INTEGER,
    assists INTEGER,
    tick INTEGER,
    souls INTEGER,
    text TEXT,
    match_id INTEGER,
    chat_number INTEGER,
    PRIMARY KEY(match_id, chat_number)
    )""")

    c.execute("""CREATE TABLE IF NOT EXISTS chat_vote (
    match_id INTEGER,
    chat_number INTEGER,
    cookie TEXT,
    vote_time INTEGER,
    type TEXT,
    PRIMARY KEY(match_id,chat_number,cookie,type)
    )
    """)
    

    c.execute("""CREATE TABLE IF NOT EXISTS items (
    game_time INTEGER,
    imbuedability BIGINT[],
    account_id INTEGER,
    kills INTEGER,
    deaths INTEGER,
    assists INTEGER,
    souls INTEGER,
    tick INTEGER,
    match_id INTEGER,
    item_number INTEGER,
    item BIGINT,
    bought BOOLEAN,
    PRIMARY KEY(match_id, item_number)
    )""")


    c.execute("""CREATE TABLE IF NOT EXISTS players (
    account_id INTEGER,
    profileurl TEXT,
    avatar TEXT,
    last_updated INTEGER,
    personaname TEXT,
    PRIMARY KEY (account_id)
    )""")

    c.execute("""CREATE TABLE IF NOT EXISTS playermatches (
    match_id INTEGER,
    account_id INTEGER,
    PRIMARY KEY (account_id,match_id)
    )""")
    c.execute("""CREATE TABLE IF NOT EXISTS aliases (
    last_match_id INTEGER,
    first_match_id INTEGER,
    account_id INTEGER,
    personaname TEXT,
    PRIMARY KEY (account_id,personaname)
    )""")
    c.execute("""CREATE TABLE IF NOT EXISTS whoparsed (
    parser TEXT,
    match_id INTEGER,
    PRIMARY KEY (match_id)
    )""")
    # c.execute("CREATE EXTENSION IF NOT EXISTS pg_ivm")
    # c.execute("DROP MATERIALIZED VIEW IF EXISTS shortnames")
    c.execute("CREATE MATERIALIZED VIEW IF NOT EXISTS playermatchcount AS SELECT account_id AS account_id,COUNT(match_id) AS matches FROM playermatches GROUP BY account_id")
    # c.execute("DROP  INDEX IF EXISTS idx_playermatchcount_account_id")
    c.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_playermatchcount_account_id ON playermatchcount (account_id) INCLUDE (matches);")
    # c.execute("DROP MATERIALIZED VIEW IF EXISTS shortnames")
    c.execute("""
        CREATE MATERIALIZED VIEW IF NOT EXISTS shortnames AS
        WITH RECURSIVE combinations(value) AS (
            SELECT ''::text
            UNION ALL
            SELECT c.value || chr(a.code)
            FROM combinations AS c
            CROSS JOIN generate_series(97, 122) AS a(code)
            WHERE length(c.value) < 3
        )
        SELECT c.value AS personaname,
            p.account_id AS account_id,
            COALESCE(m.matches, 0) AS matches
        FROM combinations AS c
        JOIN players AS p
        ON p.personaname ILIKE c.value
        LEFT JOIN playermatchcount AS m
        ON m.account_id = p.account_id;
        """) #woa is fancy
    # c.execute("ALTER TABLE chat ADD COLUMN IF NOT EXISTS tick INTEGER")
    # c.execute("ALTER TABLE match ADD COLUMN IF NOT EXISTS retrycount INTEGER")
    c.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_shortnames_account_id ON shortnames (account_id);")
    c.execute("ALTER MATERIALIZED VIEW shortnames SET TABLESPACE ssd_indexes")
    c.execute("ALTER INDEX idx_shortnames_account_id SET TABLESPACE ssd_indexes")
    c.execute("DROP MATERIALIZED VIEW IF  EXISTS playswith ")
    c.execute("CREATE MATERIALIZED VIEW IF NOT EXISTS noname AS SELECT p.account_id, p.personaname, p.avatar, p.profileurl, m.matches AS matchcount FROM players AS p LEFT JOIN playermatchcount AS m ON m.account_id = p.account_id  ORDER BY   m.matches DESC NULLS LAST limit 100")
    # c.execute("DROP INDEX IF EXISTS idx_noname_account_id")
    # c.execute("CREATE MATERIALIZED VIEW IF NOT EXISTS playswith TABLESPACE ssd_indexes AS SELECT COUNT(*) AS matches, a.account_id AS account_id_1, b.account_id AS account_id_2 FROM playermatches a JOIN playermatches b ON a.match_id = b.match_id AND a.account_id < b.account_id GROUP BY a.account_id, b.account_id HAVING COUNT(*) >= 5")
    c.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_noname_account_id ON noname (account_id);")
    # c.execute("""
    #     CREATE MATERIALIZED VIEW IF NOT EXISTS mostrecentmatch AS
    #     SELECT DISTINCT ON (pm.account_id) pm.account_id, m.match_id, m.unix
    #     FROM playermatches AS pm
    #     JOIN match AS m ON m.match_id = pm.match_id
    #     ORDER BY pm.account_id, m.unix DESC NULLS LAST, m.match_id DESC
    # """)
    # c.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_mostrecentmatch_account_id ON mostrecentmatch (account_id)")
    c.execute("ALTER table playermatchcount SET TABLESPACE ssd_indexes")
    c.execute("ALTER table whoparsed SET TABLESPACE ssd_indexes")
    c.execute("ALTER table aliases SET TABLESPACE ssd_indexes")
    
    c.execute("ALTER index idx_playermatchcount_account_id SET TABLESPACE ssd_indexes")
    c.execute("ALTER MATERIALIZED VIEW noname SET TABLESPACE ssd_indexes")
    c.execute("ALTER index idx_noname_account_id SET TABLESPACE ssd_indexes")
    # c.execute("ALTER INDEX idx_mostrecentmatch_account_id SET TABLESPACE ssd_indexes")
    c.execute("DROP MATERIALIZED VIEW IF EXISTS mostrecentmatch")
    # c.execute("ALTER TABLE events ADD COLUMN IF NOT EXISTS tick INTEGER")
    # c.execute("ALTER TABLE events ADD COLUMN IF NOT EXISTS victim_dropped_souls INTEGER")
    # c.execute("ALTER TABLE match ADD COLUMN IF NOT EXISTS parser TEXT")
    # c.execute("ALTER TABLE match DROP COLUMN IF EXISTS parser")
    # c.execute("ALTER TABLE players DROP COLUMN IF EXISTS match_ids")
    # print("making indexes")
    c.execute("DROP INDEX IF EXISTS idx_events_killer_account_id")
    # c.execute("CREATE INDEX IF NOT EXISTS idx_events_killer_account_id ON events (killer_account_id)")
    # c.execute("ALTER index idx_events_killer_account_id SET TABLESPACE ssd_indexes")
    # print("1")
    c.execute("DROP INDEX IF EXISTS idx_events_victim_account_id")
    # c.execute("CREATE INDEX IF NOT EXISTS idx_events_victim_account_id ON events (victim_account_id)")
    # c.execute("ALTER index idx_events_victim_account_id SET TABLESPACE ssd_indexes")
    # print("1.5")
    c.execute("CREATE INDEX IF NOT EXISTS idx_chat_account_id ON chat (account_id)")
    # Each table's primary key already starts with match_id.
    # c.execute("CREATE INDEX IF NOT EXISTS idx_events_match_id ON events (match_id)")
    # c.execute("CREATE INDEX IF NOT EXISTS idx_chat_match_id ON chat (match_id)")
    # c.execute("CREATE INDEX IF NOT EXISTS idx_items_match_id ON items (match_id)")
    # c.execute("DROP INDEX IF EXISTS idx_events_match_id")
    # c.execute("DROP INDEX IF EXISTS idx_chat_match_id")
    # c.execute("DROP INDEX IF EXISTS idx_items_match_id")
    # print("5")
    c.execute("DROP INDEX IF EXISTS idx_items_account_id")
    # c.execute("CREATE INDEX IF NOT EXISTS idx_items_account_id ON items (account_id)")
    # c.execute("ALTER index idx_items_account_id SET TABLESPACE ssd_indexes")
    c.execute("ALTER TABLESPACE ssd_indexes SET (effective_io_concurrency = 32)")
    c.execute("ALTER TABLESPACE ssd_indexes SET (random_page_cost = 1.1)")
    # c.execute("CREATE INDEX IF NOT EXISTS idx_match_parsedcorrectly ON match (parsedcorrectly)")
    # c.execute("DROP INDEX IF EXISTS idx_match_unparsed_broken_retrycount")
    c.execute("CREATE INDEX IF NOT EXISTS idx_match_unparsed_match_id ON match (match_id) INCLUDE (unix) WHERE parsedcorrectly = false")
    c.execute("CREATE INDEX IF NOT EXISTS idx_match_unparsed_broken_retrycount ON match (retrycount ASC NULLS FIRST, unix NULLS FIRST, match_id) INCLUDE (unix, match_id) WHERE parsedcorrectly = TRUE AND duration_s IS NULL AND (retrycount < 5 OR retrycount IS NULL);")
    c.execute("CREATE INDEX IF NOT EXISTS idx_chat_vote_search ON chat_vote (match_id,chat_number) INCLUDE (cookie,type)")
    c.execute("ALTER index idx_chat_vote_search SET TABLESPACE ssd_indexes")

    # print("6")# c.execute( # barely used, as overshadowed by currentname
    #     """CREATE TABLE IF NOT EXISTS vanityurls (
    #         vanity TEXT PRIMARY KEY,

    #         lastcheckedtimestamp BIGINT,
    #         steamid BIGINT
    

    #     )"""
    # )
    # c.execute(
    #     """CREATE TABLE IF NOT EXISTS usernames (

    #         name TEXT,

    #         steamid BIGINT,
    #         ids INTEGER[],
    #         deletedaccount BOOLEAN,
    #         PRIMARY KEY (name, steamid)

    #     )"""
    # )
    # c.execute(
    #     """CREATE TABLE IF NOT EXISTS playedwith (

    #         steamid BIGINT,
    #         steamid2 BIGINT,
    #         ids INTEGER[],
    #         sameteam BOOLEAN,
    #         UNIQUE NULLS NOT DISTINCT (steamid, steamid2, sameteam)
            
            

    #     )"""
    # )
    # c.execute(
    #     """CREATE TABLE IF NOT EXISTS logdata (
    #         id BIGINT GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY,
    #         timestamp BIGINT,
    #         ip TEXT,
    #         path TEXT,
    #         useragent TEXT,
    #         cfcountry TEXT,
    #         isclient BOOLEAN,
    #         cfray TEXT,
    #         hostname TEXT
    #     )"""
    # )
    # # print("weee")
    # c.execute(
    #     """CREATE TABLE IF NOT EXISTS currentthings (

    #         steamid BIGINT PRIMARY KEY,

    #         timestampcurrentname BIGINT,
    #         frame TEXT,
    #         avatar TEXT,
    #         currentname TEXT,
    #         vanity TEXT

    #     )"""
    # )
    # c.execute(
    #     """CREATE TABLE IF NOT EXISTS messages (
    #         id INTEGER,
    #         idwithinlogs INTEGER,
    #         message TEXT,
    #         sender TEXT,
    #         time BIGINT,
    #         name TEXT,
    #         flagged BOOLEAN,
    #         trusted BOOLEAN,
    #         PRIMARY KEY (id, idwithinlogs)
    #     )"""
    # )

    # c.execute(
    # """CREATE TABLE IF NOT EXISTS badmessages (
    #     id INTEGER,
    #     idwithinlogs INTEGER,
    #     message TEXT,
    #     sender TEXT,
    #     time BIGINT,
    #     name TEXT,
    #     PRIMARY KEY (id, idwithinlogs)
    # )"""
    # )
    # # c.execute("DROP MATERIALIZED VIEW uploadercounter")
    # c.execute(
    #     """
    #     CREATE MATERIALIZED VIEW IF NOT EXISTS uploadercounter AS
    #     SELECT
    #         (json->'info'->'uploader'->'id')::TEXT AS uploaderid,
    #         ARRAY_AGG(DISTINCT id) AS ids
    #     FROM logs_raw
    #     GROUP BY (json->'info'->'uploader'->'id')::TEXT;
    #     """
    # )

    # c.execute("CREATE UNIQUE INDEX IF NOT EXISTS name ON uploadercounter(uploaderid);")

    # c.execute("ALTER TABLE messages ADD COLUMN IF NOT EXISTS trusted BOOLEAN")
    # # print("teee")
    # c.execute("CREATE INDEX IF NOT EXISTS idx_messages_id ON messages (id)")
    # # print("a")
    # c.execute("CREATE INDEX IF NOT EXISTS idx_logs_raw_id ON logs_raw (id)")
    # # print("b")
    # c.execute("ALTER TABLE currentthings ADD COLUMN IF NOT EXISTS vanity TEXT")

    # c.execute("ALTER TABLE logs_raw ADD COLUMN IF NOT EXISTS empty BOOLEAN")
    # c.execute("ALTER TABLE logs_raw ADD COLUMN IF NOT EXISTS isduplicate BOOLEAN")
    # c.execute("ALTER TABLE logs_raw ADD COLUMN IF NOT EXISTS isreuputable BOOLEAN")
    # # c.execute("UPDATE logs_raw SET isduplicate = NULL")
    # # print("c")
    # c.execute("CREATE INDEX IF NOT EXISTS idx_logs_raw_isreuputable ON logs_raw (isreuputable)")
    # c.execute("CREATE INDEX IF NOT EXISTS idx_logs_raw_isduplicate ON logs_raw (isduplicate)")

    # c.execute("CREATE INDEX IF NOT EXISTS idx_logs_raw_empty ON logs_raw (empty)")
    # c.execute("CREATE INDEX IF NOT EXISTS idx_logs_raw_isreuputable ON logs_raw (isreuputable)")
    # c.execute("CREATE INDEX IF NOT EXISTS idx_playedwith_steamid ON playedwith (steamid)")

    # c.execute("CREATE INDEX IF NOT EXISTS idx_playedwith_steamid2 ON playedwith (steamid2)")
    # # print("d")
    # c.execute("CREATE INDEX IF NOT EXISTS idx_logs_raw_isduplicate ON logs_raw (isduplicate)")
    # # print("e")
    # # c.execute("DROP INDEX idx_messages_flagged")
    # c.execute("CREATE INDEX IF NOT EXISTS idx_messages_flagged ON messages(sender) WHERE flagged = true AND trusted IS NOT false")
    # c.execute("CREATE INDEX IF NOT EXISTS idx_messages_flaggedstuff ON messages (flagged)")
    # c.execute("CREATE INDEX IF NOT EXISTS idx_messages_time ON messages (time)")
    # c.execute("CREATE INDEX IF NOT EXISTS idx_messages_flaggedtrusted ON messages (trusted)")
    # # print("veee")

    c.execute("CREATE EXTENSION IF NOT EXISTS pg_trgm")
    # print("e")
    c.execute("CREATE INDEX IF NOT EXISTS idx_players_personaname_trgm ON players USING GIN (personaname gin_trgm_ops)")
    # print("w")
    # c.execute("CREATE INDEX IF NOT EXISTS idx_usernames_steamid ON usernames (steamid)")
    conn.commit()
    pgpool.putconn(conn)
if "chat" not in tables:
    init()
# init()

